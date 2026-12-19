from audit import *
def dens(r):
 return np.take_along_axis(r,I.reshape(8,-1),1).reshape(I.shape).mean(-1)
contrast=np.stack([dens(amp[:,s]) for s in range(2)])
out={'density':contrast.round(2).tolist(),'score':(Z1[:,:2,:,:,:26].mean(0)*1000).round(2).tolist()}
print('First row score ranges')
for s in range(2):
 vals=contrast[s,0,5:54]
 print(s,'letters',vals[vals>14*(1+s)].min(),'spaces',vals[vals<14*(1+s)].max())
def measure_range(dx,dy):
 idx=I[0,5:54]+dx
 arr=B[0]
 pp=arr[:,21+dy:48+dy,:].mean(1)
 return (base[0][:,idx]-pp[:,idx]).mean(-1)
sp=np.array([x==' ' for x in 'AND THE VICTIMS OF THE WRECK YOU FORWARDED TO THE'])
for radius in [2,4,6,8]:
 test=np.array([measure_range(a,b) for a in range(-radius,radius+1) for b in range(-radius,radius+1)])
 th=np.array([13,33])[None,:,None]
 holds=((test<th)==sp).all(-1)
 print('radius',radius,holds.sum(0),len(holds),holds.all(1).sum(),'spaces max',test[:,:,sp].max((0,2)), 'letters min',test[:,:,~sp].min((0,2)))
 for s in [0,1]:
  miss=((test<th)!=sp).sum(0)[s]
  print('miss',[(int(k+5),int(miss[k])) for k in np.where(miss>0)[0]])
# How many cases in the 36 template settings and 2 reproductions favor each reading?
for l,j,ss in [(1,13,'FINDING FISHING VIOLINS REMAINS VIEWING VICTIMS FITTING VISIBLE'),(2,7,'FORT PORT CAMP BASE FROM SITE SENT EAST'),(2,12,'WORTH NORTH WOULD SOUTH FIELD STORE FORCE'),(1,28,'WRECK CRASH CRAFT PLANE STORY PRESS TRAIN'),(3,14,'DISC DISK DISH FISH RISK FROM WILL BASE'),(6,28,'WEATHER WHETHER REPORTS ANOTHER SERVICE'),(6,36,'BALLOONS AIRCRAFT MILITARY MATERIAL RECOVERY'),(8,37,'TEMPLE SIGNAL SECRET REPEAT OFFICE')]:
 names=ss.split()
 sc=np.stack([group(Z1[:,:2],l,j,n).mean(-1) for n in names],-1)*1000
 print(l,j)
 for i,n in enumerate(names):
  print(n,sc[:,:,i].mean(0).round(1),sc[:,:,i].mean().round(1),(sc.argmax(-1)==i).sum(0))
def perm(l,k,w):
 chosen=[ch.index(c) for c in w]
 n=len(w)
 averages=Z1[:,:2].mean((0,1))[l-1,k:k+n,:26]
 vals=averages[:,chosen]
 perms=np.array(list(itertools.permutations(range(n))))
 scores=vals[np.arange(n)[None],perms].mean(1)
 return (scores>scores[0]+1e-7).sum(),len(scores)
for a,b,c in [(1,13,'VICTIMS'),(1,13,'VIEWING'),(1,13,'REMAINS'),(1,13,'FINDING'),(1,13,'FISHING'),(1,13,'VIOLINS'),(2,7,'FORT'),(2,12,'WORTH'),(5,41,'STORY'),(4,43,'ROSWELL'),(6,28,'WEATHER'),(6,36,'BALLOONS'),(1,28,'WRECK'),(8,37,'TEMPLE')]:
 print(a,c,perm(a,b,c))
json.dump(out,open('audit.json','w'),separators=(',',':'))

