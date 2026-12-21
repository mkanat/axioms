ReasonSpace is a Git submodule. Initialize it from the axioms root with
`git submodule update --init space/lean/ReasonSpace`. Follow its AGENTS.md when
changing proofs. Commit and publish those changes in ReasonSpace first.

To pin a published revision from the axioms root, fetch it in the submodule,
check out its commit there, and run:

```sh
git add space/lean/ReasonSpace
python3 tools/space_proof_index.py
python3 tools/latex/build.py space/formalized.md
git add space/formalized.md space/formalized.tex space/formalized.pdf
```

The pre-commit hook checks the paper links against the staged submodule.
