import json,sys
T=json.load(open(sys.argv[1]))['shots']; k=int(sys.argv[2]); st=int(sys.argv[3]); only=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else None
C=dict(s03=1.5,s09=1.5,s16=1.5,s06=1.15,s13=1.1); F=[(s,f,C.get(s,1)) for s in T if not only or s in only for f in range(0,T[s]['n'],st)]; tot=sum(x[2] for x in F); out=[{} for _ in range(k)]; a=0
for s,f,c in F: i=min(k-1,int(a/tot*k)); out[i].setdefault(s,[]).append(f); a+=c
print('matrix='+json.dumps(dict(include=[dict(i=f'{i:02d}',jobs=';'.join(f"{s}:{','.join(map(str,v))}" for s,v in o.items())) for i,o in enumerate(out) if o])))
