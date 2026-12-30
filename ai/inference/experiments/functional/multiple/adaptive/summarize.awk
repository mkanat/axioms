# Each file has two consecutive trials, tree first.
BEGIN { FS=OFS=","; print "path","packed","single","hard","local","all","baseline","final" }
function smaller(a,b) { return a<b ? a : b }
NR==1 { next }
$2==1 {
  file=$1
  for(i=4;i<=12;++i) cost[i]=$i
  next
}
{
  if(file!=$1 || $2!=0) exit 1
  for(i=4;i<=12;++i) cost[i]=smaller(cost[i],$i)
  single=cost[4]
  for(i=5;i<=9;++i) single=smaller(single,cost[i])
  baseline=smaller(single,$3)
  final=baseline
  for(i=10;i<=12;++i) final=smaller(final,cost[i])
  print file,$3,single,cost[10],cost[11],cost[12],baseline,final
  file=""
}
END { if(file!="") exit 1 }
