from cells import *
import sys,itertools,os
ch='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-"/?'
fonts=sorted(Path('.').glob('*.font'))
def glyphs(p):
 d=1-np.fromfile(p,np.uint8).reshape(112,len(ch),112,3)[:,:,:,0].astype(float)/255
 d=d.transpose(1,0,2)
 bounds=np.array([[np.where(c>.4)[i].min(),np.where(c>.4)[i].max()] for c in d for i in [0,1]]).reshape(len(ch),2,2)
 center=bounds.mean(2)
 size=bounds[:,:,1]-bounds[:,:,0]+1
 center[:,0]=np.median(center[:26,0])
 scale=np.median(size[:26],axis=0)
 return d,center,scale,size
def norm(v):return v/np.maximum(1e-15,np.linalg.norm(v,axis=-1,keepdims=True))
t=np.arange(-18,19,3)
ty=np.arange(-21,22,3)
def template(p,w,h,s):
 d,c,scale,sz=glyphs(p)
 # Shared horizontal scale for typewriter faces, moderate width adjustment on proportional faces.
 sy=h/scale[0]
 sx=np.full((len(ch),),w/scale[1])
 if p.stem.split('-')[0] not in ['Consolas','Courier New','Lucida Console']:
  sx*=np.clip((scale[1]/sz[:,1])**.7,.69,1.55)
 def K(grid,dist,s0):return np.exp(-.5*((grid[None,:,None]-dist[:,None,:])/s0)**2)
 a=K(ty,(np.arange(112)-c[:,0:1])*sy,s)
 b=K(t,(np.arange(112)-c[:,1:2])*sx[:,None],s)
 r=((a@d)@b.transpose(0,2,1)).reshape(len(ch),-1)
 return norm(r-r.mean(-1,keepdims=True))
def observations(dx=0,dy=0):
 # Evaluate centered normalized local contrasts at a fixed number of sample sites.
 yl,xl=np.meshgrid(ty,t,indexing='ij')
 grid=np.indices(X.shape)
 gx=X[:,:,None]+xl.ravel()+dx+np.where(grid[1][:,:,None]<20,.10,.045)*yl.ravel()
 gy=yl.ravel()+34+dy
 gx=np.clip(gx.round().astype(int),0,2239)
 dat=sB[grid[0][:,:,None],:,gy,gx].transpose(3,0,1,2)
 dat=np.concatenate([dat,dat[:1]+dat[1:]*.47],axis=0)
 return norm(dat.mean(-1,keepdims=True)-dat)
sB=box(box(B,2,-2),2)
shifts=np.array(list(itertools.product([-4,-2,0,2,4],repeat=2)))
def run():
 o=np.stack([observations(*d) for d in shifts],axis=0)
 shape=o.shape[:-1]
 data=o.reshape(-1,o.shape[-1])
 results=[]
 for w,h,s in [(25,27,6),(28,29,7.5),(24,25,5)]:
  for fp in fonts:
   model=template(fp,w,h,s)
   cc=(data@model.T).reshape(*shape,len(ch))
   score=(cc-0.0018*(shifts**2).sum(-1)[:,None,None,None,None]).max(0)
   results.append(score.astype('f4'))
 np.save('scores.npy',np.stack(results))
tests=[(2,4,'AT'),(2,7,'FORT','PORT','CAMP','FROM','SENT','BASE','SITE','WILL','THAT'),(2,12,'WORTH','NORTH','FORCE','FIELD','ARMY.','WHERE','WOULD','FOUND','THERE'),(2,19,'TEX','TEX.','TEXA','NEW','JUL'),(6,28,'WEATHER','WHETHER','ANOTHER','REPORTS','REMAINS','MESSAGE','ORDERED','VICTIMS','SERVICE'),(6,36,'BALLOONS','BALLOON.','BALLOON,','BALLOON?','BALL00NS','AIRCRAFT','MILITARY','MATERIAL','RECOVERY','DISPATCH'),(1,5,'AND','ARE','4TH','THE','NEW'),(1,9,'THE','YOU','AND','FOR','OUR','ALL','WAS'),(1,13,'VICTIMS','REMAINS','VIEWING','FINDING','VISTING','DETAILS','REPORTS','OBJECTS','DEBRIS.','VICINITY'[:7],'PORTION','LETTERS','CONTENT','PIECES.','WEATHER','MESSAGE','OFFICER','DISK(S)'[:4]),(1,21,'OF','ON','IN','OR','TO'),(1,24,'THE','YOU','AND','FOR','OUR','ALL','WAS'),(1,28,'WRECK','WRECK.','WECKS','WHOLE','CRASH','CABLE','STORY','TRAIN','FIELD','PRESS','CRAFT','WRECK','WRECK'),(1,34,'YOU','AND','FOR','THE'),(1,38,'FORWARDED','COMMANDED','REQUESTED','DELIVERED','RECEIVING','PUBLISHED','RECOVERED','MENTIONED','CONFIRMED','FORWARDER'),(1,48,'TO','OF','WE','IN'),(1,51,'THE','FLY','YOU','OUR'),(3,6,'IN','ON','OF','TO'),(3,9,'THE','YOU','AND','FOR','OUR','ALL','WAS'),(3,13,'"DISC"','"DISK"','FLYING','SAUCER','DEBRIS','REPORT','OBJECT','WEIGHT','ORDERS','ORDERS'),(3,14,'DISC','DISK','THIS','FOUR','ONLY','BASE','FROM','DISH','WILL','TIME'),(3,35,'THE','LOS','FOR','YOU'),(3,39,'ALAMOS','ROSWEL','ARMIES','FLYING'),(4,40,'AT','OF','ON','IN','TO'),(4,43,'ROSWELL','WEATHER','FORWARD','MESSAGE'),(5,30,'MEANING','WEATHER','VICTIMS','REMAINS','REPORTS'),(5,38,'OF','IF','TO','ON'),(5,41,'STORY','TODAY','OTHER','WRECK','FIELD','THERE'),(5,47,'AND','FOR','ARE','THE'),(6,8,'ONLY','SHOW','WITH','FROM','WILL'),(6,13,'ONLY','SHOW','WITH','FROM','WILL'),(6,25,'BY','OF','IF','ON','IN','TO','OR'),(6,45,'WOULD','COULD','WHICH','THEIR','THOSE','THERE','STORY'),(6,51,'SENT','WERE','USED','WAVE','HAVE','THAT','WILL','WITH'),(7,12,'AND','THE','OUR','FOR'),(7,16,'LAND','SEND','ONLY','WERE','SHOW'),(7,31,'CREWS','STORY','OTHER','FIRST','RAMEY'),(8,37,'TEMPLE','RAMEY.','RAMEY,','RAMEY','SIGNAL','REPEAT','SECRET')]
def group(Z,l,j,s):
 return np.stack([Z[...,l-1,j+i,ch.index(c)] for i,c in enumerate(s)],-1)
def analyst(Z):
 for l,j,*names in tests:
  v=Z[:,2,l-1,j:j+len(names[0]),:26].mean(0)
  S=''.join(ch[k] for k in v.argmax(1))
  def score(s):
   a=group(Z[:,:,],l,j,s)
   base=Z[:,:,l-1,j:j+len(s),:26].mean(-1)
   return round((a-base).mean()*1000,1)
  print(l,j,S,' '.join('%s=%.1f'%(s,score(s)) for s in dict.fromkeys(names)))
if __name__=='__main__':
 if not Path('scores.npy').exists():run()
 Z=np.load('scores.npy')
 analyst(Z)

