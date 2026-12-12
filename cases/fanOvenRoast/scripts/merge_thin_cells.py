"""Conservative planar cell union: remove internal faces, never move geometry.
Only convex unions are accepted; retain all perimeter vertices for conformity.
Used only if the layered mesh contains sub-1.3 mm planar-width residual cells.

    python3 scripts/merge_thin_cells.py runs/<run>   (after gmshToFoam; the study's script, unchanged but for
                                                      this note: on this mesh it makes 8 unions, 22,647 cells to
                                                      22,639, and writes merge_thin_report.json)
"""
from pathlib import Path
import re,numpy as np,json,sys
case=Path(sys.argv[1]);p=case/'constant/polyMesh';threshold=.0013
pts=np.array([[float(v) for v in a.split()] for a in re.findall(r'\(([-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+)\)',(p/'points').read_text())])
faces=[list(map(int,a.split())) for a in re.findall(r'\d+\(([^()]*)\)',(p/'faces').read_text())]
def labels(name):
 s=(p/name).read_text();s=s[s.index('(')+1:s.rindex(')')];return np.array([int(v) for v in s.split()])
own=labels('owner');nei=labels('neighbour');N=int(own.max()+1);bd=(p/'boundary').read_text();patches=[]
for name,body in re.findall(r'(\w+)\s*\{([^{}]*)\}',bd):
 nf=re.search(r'nFaces\s+(\d+)',body);st=re.search(r'startFace\s+(\d+)',body)
 if nf and st:patches.append((name,int(st[1]),int(nf[1])))
xy=pts[pts[:,2]<1e-8,:2];key=lambda q:tuple(np.round(q,12));mapping={key(q):i for i,q in enumerate(xy)}
polys={};tags={}
for name,start,count in patches:
 for fi in range(start,start+count):
  q=pts[faces[fi]]
  if name=='frontAndBack':
   if np.max(q[:,2])<1e-8:
    poly=[mapping[key(v[:2])] for v in q];a=xy[poly];area=np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1));polys[int(own[fi])]=poly if area>0 else poly[::-1]
  else:
   qq=np.unique(q[:,:2],axis=0);assert len(qq)==2;tags[tuple(sorted(mapping[key(v)] for v in qq))]=name
assert len(polys)==N
width=lambda a: min(np.ptp((e[0]*(a[:,1]-a[i,1])-e[1]*(a[:,0]-a[i,0]))/np.linalg.norm(e)) for i,e in enumerate(np.roll(a,-1,axis=0)-a))
def combine(a,b):
 ed={}
 for poly in [a,b]:
  for u,v in zip(poly,poly[1:]+poly[:1]):
   k=tuple(sorted([u,v]));
   if k in ed:del ed[k]
   else:ed[k]=(u,v)
 outmap=dict(ed.values())
 if len(outmap)!=len(ed):return
 start=next(iter(outmap));out=[start];u=outmap[start]
 while u!=start and len(out)<=len(ed):out.append(u);u=outmap.get(u,start)
 if len(out)!=len(ed):return
 q=xy[out];v=np.roll(q,-1,axis=0)-q;c=v[:,0]*np.roll(v[:,1],-1)-v[:,1]*np.roll(v[:,0],-1)
 if c.min()<-1e-13:return
 return out
merged=[]
while True:
 widths={i:width(xy[a]) for i,a in polys.items()};bad=sorted((i for i,w in widths.items() if w<threshold-1e-9),key=lambda i:widths[i])
 if not bad:break
 adjacency={}
 for i,a in polys.items():
  for u,v in zip(a,a[1:]+a[:1]):adjacency.setdefault(tuple(sorted([u,v])),[]).append(i)
 changed=False
 for i in bad:
  opts=[]
  for u,v in zip(polys[i],polys[i][1:]+polys[i][:1]):
   for j in adjacency[tuple(sorted([u,v]))]:
    if i==j:continue
    out=combine(polys[i],polys[j])
    if out is not None:
     w=width(xy[out]);area=abs(np.sum(xy[out,0]*np.roll(xy[out,1],-1)-xy[out,1]*np.roll(xy[out,0],-1)))/2
     if w>=threshold-1e-9:opts.append((area,j,out,w))
  if opts:
   _,j,out,w=min(opts,key=lambda v:v[0]);polys[i]=out;del polys[j];merged.append([i,j,float(widths[i]),float(w)]);changed=True;break
 if not changed:raise RuntimeError(f'Cannot remove {len(bad)} thin cells via convex union; min width={min(widths.values())}')
ids={old:i for i,old in enumerate(sorted(polys))};edgecells={}
for old in sorted(polys):
 a=polys[old]
 for u,v in zip(a,a[1:]+a[:1]):edgecells.setdefault(tuple(sorted([u,v])),[]).append((ids[old],u,v))
ff=[];oo=[];nn=[];patchfaces={name:[] for name,st,cnt in patches};n=len(xy)
for k,cells in edgecells.items():
 assert len(cells)<=2
 owner,u,v=cells[0];face=[u,v,v+n,u+n]
 if len(cells)==2:ff.append(face);oo.append(owner);nn.append(cells[1][0])
 else:patchfaces[tags[k]].append((face,owner))
order=sorted(range(len(nn)),key=lambda i:(oo[i],nn[i]))
ff=[ff[i] for i in order];oo=[oo[i] for i in order];nn=[nn[i] for i in order]
for old in sorted(polys):
 a=polys[old];i=ids[old];patchfaces['frontAndBack'] +=[(a[::-1],i),([v+n for v in a],i)]
patchout=[]
for name,_,_ in patches:
 st=len(ff);lst=patchfaces[name]
 for face,i in lst:ff.append(face);oo.append(i)
 patchout.append((name,st,len(lst)))
H=lambda obj,cls:f'FoamFile\n{{version 2.0; format ascii; class {cls}; object {obj};}}\n'
def w(name,cls,arr): (p/name).write_text(H(name,cls)+str(len(arr))+'\n(\n'+'\n'.join(arr)+'\n)\n')
points=np.r_[np.c_[xy,np.zeros(n)],np.c_[xy,np.full(n,.01)]]
w('points','vectorField',['('+' '.join(f'{v:.12g}' for v in a)+')' for a in points]);w('faces','faceList',[str(len(a))+'('+' '.join(map(str,a))+')' for a in ff]);w('owner','labelList',list(map(str,oo)));w('neighbour','labelList',list(map(str,nn)))
(p/'boundary').write_text(H('boundary','polyBoundaryMesh')+str(len(patchout))+'\n(\n'+''.join(f'{name}\n{{type {"empty" if name=="frontAndBack" else "wall"}; nFaces {count}; startFace {start};}}\n' for name,start,count in patchout)+')\n')
for name in ['cellZones','faceZones','pointZones']:(p/name).unlink(missing_ok=True)
res={'initial_cells':N,'final_cells':len(polys),'convex_cell_unions':len(merged),'minimum_planar_width_mm':min(widths.values())*1000,'geometry_nodes_moved':False,'unions':merged};(case/'merge_thin_report.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k!='unions'},indent=2))
