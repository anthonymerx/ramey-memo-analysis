import numpy as np,json
from pathlib import Path
B=np.fromfile('bands.dat','<f4').reshape(8,2,69,2240).astype('f8')
L=json.load(open('centers.json'))
def box(M,r,axis=-1):
 V=M.swapaxes(-1,axis)
 pad=[(0,0)]*(V.ndim-1)+[(r+1,r)]
 Q=np.pad(V,pad,mode='edge').cumsum(-1)
 return ((Q[...,r*2+1:]-Q[...,:-r*2-1])/(2*r+1)).swapaxes(-1,axis)
edge=(B[:,:,2:12,:].mean(2)+B[:,:,57:67,:].mean(2))*.5
base=box(edge,23)
amp=base-B[:,:,21:48,:].mean(2)
mask=np.zeros((8,2240))
for l,pt in enumerate(L):
 mask[l,pt[0][0]+24:pt[-1][0]-24]=1
D=(amp[:,0]+amp[:,1]*.47)*.5
C=(box(D,4)+box(D,2))*.5
def fft_range(r,s):
 d=D[:,r:s]-box(D,55)[:,r:s]
 c=d*mask[:,r:s]
 periods=np.arange(24.,50.0,.2)
 Z=c@np.exp(2j*np.pi*np.arange(r,s)[:,None]/periods[None])
 P=(abs(Z)**2).sum(0)
 p=periods[P.argmax()]
 print(r,s,'period',round(p,2),'strength',round(P.max()/np.median(P),2),'offsets',np.round(np.angle(Z[:,P.argmax()])/(2*np.pi)*p,1),'top per row',periods[abs(Z).argmax(1)].round(1))
if __name__=='__main__':
 for a,b in [(80,730),(100,460),(340,820),(450,830),(960,2140),(960,1550),(1500,2110),(100,2120)]:fft_range(a,b)
 for l in range(8):
  print('row',l+1)
  V=C[l];maxs=np.nonzero((V>np.roll(V,1))&(V>=np.roll(V,-1))&(mask[l]>0))[0]
  peaks=[]
  for k in sorted(maxs,key=lambda k:-V[k]):
   if all(abs(k-x)>18 for x in peaks) and V[k]>9: peaks.append(k)
  print(' '.join(f'{k}/{V[k]:.0f}' for k in sorted(peaks)))

