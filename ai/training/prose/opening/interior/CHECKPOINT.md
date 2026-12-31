# Interior checkpoint

2023 complete. On 31,573,483 development cuts One/Edge/Tie/Common recovered
1,889,376/1,893,930/1,894,253/1,895,003 sixes. Pair helps earlier positions.

Run from repository root after 16:20 UTC. Need shared opening sites, frames,
letters, votes, ties, primary, column, literal One, overlap and link indexes.
Use meaning/current.sha256 per dependency.md. Run development first. Change s to
test only after release and shared outputs. Append results to READMEs.

```bash
set -e
a=ai/training/prose/opening/interior
m=ai.training.prose.opening.interior
s=dev
study() {
 local d=$1 p x o
 shift
 p=${d//\//.}
 for x do
   o=$x
   case $x in
     run|batch) o=write;;
   esac
   python3 -m "$m${p:+.$p}.$x" "$s" > "$a/$d/$s-$o.txt"
 done
 sha256sum "$a/$d/$s"-*.txt > "$a/$d/$s.sha256"
}
r=live/rollout
if [ "$s" = test ]; then
 study "" run audit report
 study sensitivity run measure audit
 study resolve run report
 study mutual run audit report
 study mutual/columns run audit report
 study live check
 study "$r" batch report audit
 study "$r/exit" report audit
fi
python3 -m "$m.meaning.run" "$s" align > "$a/meaning/$s-align.txt"
python3 -m "$m.meaning.placement.run" "$s" > "$a/meaning/placement/$s-write.txt"
python3 -m "$m.meaning.run" "$s" labels > "$a/meaning/$s-labels.txt"
study meaning parity audit report
study meaning/placement audit report
study "$r/width" run report
if awk '$1=="pair"&&$2=="unknown"&&$3>=500{yes=1} END{exit !yes}' "$a/$r/width/dev-write.txt"; then
 study "$r/width/witnesses" run audit replay report
fi
```
