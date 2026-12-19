from templates import *
Z=np.load('scores.npy').astype(float)
W=Z[...,:26]
filtercells=(V>18)& (mask[np.arange(8)[:,None],np.round(X).astype(int)]>0)
def debias(Z):
 z=Z-Z[...,:26].mean(-1,keepdims=True)
 return z-z[:,:,filtercells,:].mean(2)[:,:,None,None,:]
Z1=debias(Z)
if __name__=='__main__':
 import math
 print('chars',filtercells.sum())
 for name,z in [('normal',Z),('debias',Z1)]:
  print(name)
  for l,j,*names in tests:
   chars=z.mean((0,1))[l-1,j:j+len(names[0]),:26]
   aa=np.argsort(-chars,axis=-1)
   top=''.join(ch[k] for k in aa[:,0])
   def val(s): return group(z,l,j,s).mean()
   vals=sorted([(val(s),s) for s in set(names) if len(s)==len(names[0])],reverse=True)
   rank=[np.where(r==ch.index(k))[0][0]+1 for r,k in zip(aa,names[0]) if k.isalpha()]
   def show(s):
    vals=np.array([x[:,ch.index(a)] for x,a in zip([chars]*len(s),s) if a.isalpha()]).T
    if vals.shape[1]!=len(s):return ''
    rr=vals-vals.mean(0,keepdims=True)-vals.mean(1,keepdims=True)+vals.mean()
    sd=np.sqrt((rr**2).sum()/(len(s)-1))
    return f'{np.trace(rr)/sd:4.2f}'
   print(l,j,top,names[0],','.join(map(str,rank)),', '.join(f'{n}={a*1000:.1f}({show(n)})' for a,n in vals[:5]))

