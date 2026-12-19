import numpy as n
P=n.array([[1160,340,512,362],[1010,455,424,400],[1207,431,524,412],[1475,395,662,431],[1250,501,537,455],[800,385,337,344],[1090,343,473,353],[928,370,392,346],[1395,850,565,648],[2100,482,965,551],[2720,331,1292,558],[2180,840,960,743],[2400,836,1065,767],[2920,550,1367,697],[2800,490,1328,640],[2800,344,1327,574],[2430,333,1157,527],[1730,540,760,530],[1445,490,634,469],[1600,800,670,637]])
F=n.fromfile("memo.jpg.raw",n.uint8).reshape(970,2976,3)[:,:,0]
S=n.fromfile("fig81.jpg.raw",n.uint8).reshape(3300,2200,3)[:,:,0]
def make(X,Y,o=1):
 q=[X*0+1,X,Y]
 if o>1:q+=[X**2,X*Y,Y**2]
 return n.stack(q,-1)
def reg(X,Z):return n.linalg.lstsq(X,Z,rcond=None)[0]
A=reg(make(*P[:,:2].T),P[:,2:]*2)
print(A)
def local(A,cx,cy,delta,step,L,ref):
 y,x=n.mgrid[-L:L:step,-L:L:step]
 x=x.ravel()+cx;y=y.ravel()+cy
 u,v=n.rint(make(x,y,len(A)//3)@A).astype(int).T
 offsets=n.arange(-delta,delta+1,step)
 xx,yy=n.meshgrid(offsets,offsets)
 e=ref[0][y,x].astype(n.float32); e-=e.mean()
 j=ref[1][3299-u-xx.reshape(-1,1),v+yy.reshape(-1,1)].astype(n.float32)
 j-=j.mean(1,keepdims=True)
 scores=n.einsum('ij,j->i',j,e)/n.sqrt(n.einsum('ij,ij->i',j,j)*(e@e))
 b=n.argmax(scores)
 return [cx,cy,xx.ravel()[b],yy.ravel()[b],scores[b]]
def sm(a,r):
 a=a.astype(float)
 for dim in (0,1):
  a=a.swapaxes(0,dim);b=n.pad(a,((r+1,r),(0,0)),mode='edge').cumsum(0)
  a=((b[r*2+1:]-b[:-r*2-1])/(r*2+1)).swapaxes(0,dim)
 return a
def refine(A,r,rad,step,L,order):
 d=[sm(z,r)-sm(z,18) for z in (F,S)]
 C=n.array([local(A,cx,cy,rad,step,L,d) for cx in range(860,2890,140) for cy in range(305,860,110)])
 M=make(*C[:,:2].T,order)
 Q=make(*C[:,:2].T,len(A)//3)@A+C[:,2:4]
 B=reg(M,Q)
 for i in range(5):
  R=n.linalg.norm(M@B-Q,axis=1); good=(R<max(2,2*n.median(R)))&(C[:,4]>.17)
  B=reg(M[good],Q[good])
 print(B.round(7),'N',good.sum(),'median residual',round(n.median(R),2),n.percentile(C[:,4],[25,50,75]).round(2))
 return B
A=refine(A,4,28,4,84,1)
A=refine(A,3,10,2,76,2)
A=refine(A,2,5,1,63,2)
import json
open('mapping.json','w').write(json.dumps(A.tolist()))

