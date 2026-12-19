from measure import *
x=np.arange(56)
X=np.zeros((8,len(x)))
for i in range(8):
 xl=(11+i*7.8)+x*38.2
 xr=(1.7+i*3.23)+x*38.8
 X[i]=np.interp(x,[0,16,20,22,25,55],[xl[0],xl[16],xl[20]-(1.5*i+2),xl[22]-(3*i+3),xr[25],xr[55]])
X[6,:22]-=np.interp(x[:22],[0,10,20],[0,0,8])
j=np.arange(-14,15)
I=X.round().astype(int)[...,None]+j
V=np.take_along_axis(D,I.reshape(8,-1),1).reshape(I.shape).mean(-1)
if __name__=='__main__':
 print('   '+' '.join('%02d'%v for v in x))
 for i in range(8):
  print(i+1,'',' '.join('%2d'%min(99,v) if v>=10 else ' ·' if v>5 else '  ' for v in V[i]))
 for i in range(8):
  print(i+1,'',''.join('█' if v>=23 else '▒' if v>15 else '·' if v>9 else ' ' for v in V[i]))
 print('starting center',X[:,0]);print('end center',X[:,55])
 json.dump({'X':X.round(2).tolist(),'V':V.round(2).tolist()},open('cells.json','w'))


