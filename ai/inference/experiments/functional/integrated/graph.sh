#!/usr/bin/env bash
# Run from the repository root. Supply the stock graph reader and an output
# directory. Times are individual wall-clock observations, including startup.
set -euo pipefail
d=$(dirname "$0")
reader=$1
out=$2
mkdir -p "$out"
ulimit -v 1048576

# Stop the original driver after constructing the graph and its corrections.
# If at most 1/16 of pairs require records, run only the fixed mode 15.
# The unmodified reader checks the resulting archive in a separate process.
sed '/^  auto rec = records(ranks);/q' "$d/../multiple/graph/mix.cpp" > "$out/gate.cpp"
cat >> "$out/gate.cpp" <<'CPP'
  int recordsCount = 0, pairs = n * (n - 1) / 2;
  for (int i = 0; i < n; ++i)
    for (int j = i + 1; j < n; ++j)
      recordsCount += rec[i][j] != 0;
  cout << recordsCount << ',' << pairs << ',';
  if (16 * recordsCount > pairs) {
    cout << ',';
    return 0;
  }
  auto start = chrono::steady_clock::now();
  Bytes bytes = {'G', 'M', '0', '1', Byte(n), Byte(n / 256), Byte(15)};
  transcode(bytes, &rec);
  ofstream f(argv[2], ios::binary);
  f.write(reinterpret_cast<char *>(bytes.data()), bytes.size());
  f.close();
  check(bool(f));
  auto elapsed = chrono::steady_clock::now() - start;
  cout << bytes.size() << ',' << chrono::duration_cast<chrono::microseconds>(elapsed).count();
}
CPP
g++ -std=c++20 -O3 -march=native -include chrono "$out/gate.cpp" -o "$out/gate"
echo input,records,pairs,bytes,gate_ms,encode_ms,decode_ms
for src in tmp/fc-holdout/*.bin; do
    file="$out/$(basename "$src")"
    start=$(date +%s%N)
    row=$("$out/gate" "$src" "$file")
    stop=$(date +%s%N)
    IFS=, read -r records pairs bytes micros <<< "$row"
    gate=$(((stop - start - 1000 * micros + 500000) / 1000000))
    if [[ -n "$bytes" ]]; then
        start=$(date +%s%N)
        "$reader" decode "$file" "$out/recovered"
        stop=$(date +%s%N)
        cmp "$src" "$out/recovered"
        echo "$src,$records,$pairs,$bytes,$gate,$(((micros+500)/1000)),$(((stop-start+500000)/1000000))"
    else
        echo "$src,$records,$pairs,,$gate,,"
    fi
done
