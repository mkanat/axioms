#!/usr/bin/env bash
# Optional Linux wrapper. The memory limit applies to the entire process
# tree, including Lake, the compiler and all of their child processes.
set -euo pipefail
cd "$(dirname "$0")"

if [[ ${1:-} != --limited ]]; then
  exec systemd-run --user --scope --quiet -p MemoryHigh=4G -p MemoryMax=6G \
    -p MemorySwapMax=0 -p CPUQuota=180% env LEAN_NUM_THREADS=1 \
    bash check.sh --limited "$@"
fi
shift

group="/sys/fs/cgroup$(cut -d: -f3 /proc/self/cgroup)"
test "$(cat "$group/memory.max")" = 6442450944
test "$(cat "$group/memory.swap.max")" = 0
show_peak() {
  printf 'Scope peak %s bytes\n' "$(cat "$group/memory.peak")"
}
trap show_peak EXIT

if [[ -x .lake/toolchain/bin/lake ]]; then
  export PATH="$PWD/.lake/toolchain/bin:$PATH"
fi

case "${1:-test}" in
  cache) args=(exe cache get Knowing.lean) ;;
  test) args=(test) ;;
  replay)
    module=${2:-Book}
    if [[ ! "$module" =~ ^[A-Za-z][A-Za-z0-9]*$ || ! -f Knowing/$module.lean ]]; then
      echo "Supply one module from the Knowing directory." >&2
      exit 2
    fi
    args=(env leanchecker -v "Knowing.$module")
    ;;
  *) echo 'Usage: bash check.sh [cache|test|replay [module]]' >&2; exit 2 ;;
esac

want=$(cut -d: -f2 lean-toolchain)
case "$(lean --version)" in
  "Lean (version ${want#v},"*) ;;
  *) echo "Expected Lean $want in this directory." >&2; exit 1 ;;
esac
lake "${args[@]}"
