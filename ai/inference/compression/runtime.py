"""Read only the weights needed for each CPU operation of a local language model.

Single process, single inference at a time. Matrix products run at their original
shape and dtype. Embeddings may gather just the rows in use. No remote model
code is used.
"""

from __future__ import annotations

import sys
from functools import partial
from importlib import import_module
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.archive import Archive
from torch import nn

if TYPE_CHECKING:
    from pathlib import Path

    from torch import Tensor

_DTYPES = {"F32": torch.float32, "F16": torch.float16, "BF16": torch.bfloat16}
_EMBEDDING = {
    "gpt2": "wte.weight",
    "gpt_neox": "gpt_neox.embed_in.weight",
    "llama": "model.embed_tokens.weight",
}


def _lookup_ids(module: nn.Module, args: tuple[object, ...]) -> Tensor | None:
    if (
        type(module) is not nn.Embedding
        or module.padding_idx is not None
        or module.max_norm is not None
        or len(args) != 1
    ):
        return None
    ids = args[0]
    if (
        isinstance(ids, torch.Tensor)
        and ids.device.type == "cpu"
        and ids.dtype in {torch.int32, torch.int64}
        and 0 < ids.numel() < module.num_embeddings
    ):
        return ids
    return None


def _attach(
    module: nn.Module,
    args: tuple[object, ...],
    *,
    archive: Archive,
    mapping: dict[str, str],
) -> tuple[Tensor] | None:
    if torch.is_grad_enabled() or module.training:
        raise RuntimeError(
            "Streaming weights require evaluation under torch.inference_mode()"
        )
    ids = _lookup_ids(module, args)
    if ids is not None:
        # An unmodified embedding lookup only copies rows, with no arithmetic.
        # Use consecutive IDs indexing exactly those rows, including repeats.
        name = mapping["weight"]
        dtype = _DTYPES[archive.info[name].dtype]
        rows = archive.rows(name, ids.flatten().numpy().tolist())
        subset = torch.frombuffer(rows, dtype=dtype).view(ids.numel(), -1)
        module.weight = nn.Parameter(subset, requires_grad=False)
        return (torch.arange(ids.numel(), dtype=ids.dtype, device="cpu").view_as(ids),)
    for key, name in mapping.items():
        spec = archive.info[name]
        data = archive.tensor(name)
        param = torch.frombuffer(data, dtype=_DTYPES[spec.dtype]).view(spec.shape)
        setattr(module, key, nn.Parameter(param, requires_grad=False))
    return None


def _release(
    module: nn.Module,
    _args: tuple[object, ...],
    _output: object,
    *,
    prior: dict[str, nn.Parameter],
) -> None:
    for key, parameter in prior.items():
        setattr(module, key, parameter)


def _keys(kind: str, *, prefixed: bool, tied: bool, key: str) -> str:
    output = "embed_out.weight" if kind == "gpt_neox" else "lm_head.weight"
    if tied and key == output:
        key = "transformer.wte.weight" if kind == "gpt2" else _EMBEDDING[kind]
    if kind == "gpt2" and not prefixed:
        return key.removeprefix("transformer.")
    return key


def stream(directory: Path, archive: Archive) -> nn.Module:
    """Bind local weights to a compatible empty Transformers model.

    `directory` supplies only config.json. The archive's file must stay open.
    Check the archive's complete digest before attaching any parameters.
    """
    if sys.byteorder != "little":
        raise ValueError("Streaming requires a little-endian CPU")
    archive.verify()
    api = import_module("transformers")
    setup = import_module("transformers.modeling_utils")
    cfg = api.AutoConfig.from_pretrained(
        directory, local_files_only=True, trust_remote_code=False
    )
    kind: str = cfg.model_type
    if kind not in _EMBEDDING:
        raise ValueError(f"No streaming adapter for {kind!r}")
    prefixed = "transformer.wte.weight" in archive.info
    tied: bool = cfg.tie_word_embeddings
    embedding = _EMBEDDING[kind]
    if kind == "gpt2" and prefixed:
        embedding = "transformer.wte.weight"
    if embedding not in archive.info or archive.info[embedding].dtype not in _DTYPES:
        raise ValueError("Unsupported or missing embedding tensor")
    dtype = _DTYPES[archive.info[embedding].dtype]
    with setup.init_empty_weights(), setup.no_init_weights():
        model: nn.Module = api.AutoModelForCausalLM.from_config(
            cfg, dtype=dtype, attn_implementation="sdpa", trust_remote_code=False
        )
    model.eval().requires_grad_(requires_grad=False)
    used: set[str] = set()
    for prefix, module in model.named_modules():  # pyrefly: ignore[partially-unknown-type]
        prior = dict(module.named_parameters(recurse=False))
        if not prior:
            continue
        mapping: dict[str, str] = {}
        for key, parameter in prior.items():
            name = _keys(kind, prefixed=prefixed, tied=tied, key=f"{prefix}.{key}")
            spec = archive.info.get(name)
            if (
                spec is None
                or spec.shape != tuple(parameter.shape)
                or _DTYPES.get(spec.dtype) != parameter.dtype
                or parameter.device.type != "meta"
            ):
                raise ValueError(f"Incompatible checkpoint parameter {name!r}")
            used.add(name)
            mapping[key] = name
        module.register_forward_pre_hook(
            partial(_attach, archive=archive, mapping=mapping)
        )
        module.register_forward_hook(partial(_release, prior=prior), always_call=True)
    # Older checkpoints persist these buffers. The pinned Transformers loader
    # regenerates them from config on both the reference and streaming paths.
    for name in archive.info.keys() - used:
        if kind == "gpt2" and name.endswith(".attn.bias"):
            continue
        if kind == "gpt_neox" and name.endswith(
            (
                ".attention.bias",
                ".attention.masked_bias",
                ".attention.rotary_emb.inv_freq",
            )
        ):
            continue
        raise ValueError(f"Unconsumed checkpoint tensor {name!r}")
    return model


def reference(directory: Path, dtype: torch.dtype) -> nn.Module:
    """Load the original local Safetensors with the same attention backend."""
    api = import_module("transformers")
    model, info = api.AutoModelForCausalLM.from_pretrained(
        directory,
        dtype=dtype,
        attn_implementation="sdpa",
        trust_remote_code=False,
        local_files_only=True,
        use_safetensors=True,
        output_loading_info=True,
    )
    if any(info.values()):
        raise ValueError(f"Unexpected parameters in reference loader: {info}")
    result: nn.Module = model.eval().requires_grad_(requires_grad=False)
    return result


def complete(directory: Path, path: Path, prompt: str, count: int) -> str:
    """Greedily decode a fixed number of tokens using just an archive and JSON."""
    if count <= 0:
        raise ValueError("Specify a positive number of tokens")
    tokenizer = import_module("tokenizers").Tokenizer.from_file(
        str(directory / "tokenizer.json")
    )
    initial: list[int] = tokenizer.encode(prompt).ids
    if not initial:
        raise ValueError("The prompt needs at least one token")
    supplied = torch.tensor([initial])
    generated: list[int] = []
    with path.open("rb") as file:
        archive = Archive(file)
        model = stream(directory, archive)
        cache = None
        with torch.inference_mode():
            for _ in range(count):
                out = model(supplied, past_key_values=cache, use_cache=True)
                logits: Tensor = out.logits[:, -1, :]
                if not logits.isfinite().all():
                    raise ValueError("Nonfinite logits")
                supplied = logits.argmax(dim=-1, keepdim=True)
                generated.append(int(supplied[(0, 0)]))
                cache = out.past_key_values
    answer: str = tokenizer.decode(generated)
    return answer
