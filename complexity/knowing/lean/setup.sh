#!/usr/bin/env bash
# Supply the external source roots. Do not build their
# respective projects or modify any existing checkout.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .lake/sources

check_source() {
  local dir=$1 rev=$2
  if [[ $(git -C "$dir" rev-parse HEAD) != "$rev" ]]; then
    printf 'Expected revision %s at %s. Existing files left untouched.\n' "$rev" "$dir" >&2
    return 1
  fi
  if ! git -C "$dir" -c core.fsmonitor=false diff --quiet HEAD -- '*.lean'; then
    printf 'Lean sources at %s have local changes. Use a clean source tree.\n' "$dir" >&2
    return 1
  fi
}

prepare_source() {
  local name=$1 rev=$2 repo=$3 source=$4
  local root=".lake/sources/$name"
  if [[ -d "$root" || -L "$root" ]]; then
    check_source "$root" "$rev"
  elif [[ -n "$source" ]]; then
    check_source "$source" "$rev"
    ln -s "$(cd "$source" && pwd -P)" "$root"
  else
    local work
    work=$(mktemp -d ".lake/sources/$name.XXXXXXXX")
    git init --quiet "$work"
    git -C "$work" remote add origin "$repo"
    git -C "$work" fetch --quiet --depth=1 origin "$rev"
    git -C "$work" checkout --quiet --detach FETCH_HEAD
    check_source "$work" "$rev"
    mv "$work" "$root"
  fi
  printf '%s at %s\n' "$name" "$rev"
}

prepare_source formal-conjectures c2d681a89b291440271c18c74b1748f5053cab96 \
  https://github.com/google-deepmind/formal-conjectures.git "${FC_ROOT:-}"
prepare_source google-formal-papers 6fbdced1be1cb1154052f19f5ca64052e32dc819 \
  https://github.com/google-deepmind/formal-papers.git "${PAPERLIB_ROOT:-}"
prepare_source cslib 25276c4f91decbefca686493af028a1319b293a0 \
  https://github.com/leanprover/cslib.git "${CSLIB_ROOT:-}"
prepare_source cslib-frontier 7c25159ebb6c524deab1ccb0128ec99b9b4c1baf \
  https://github.com/cslib-community/cslib-frontier.git "${FRONTIER_ROOT:-}"
python3 stage.py
