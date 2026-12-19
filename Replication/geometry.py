"""Determine the geometry of the first long visible row without a proposed string.
Coordinates refer to the Commons reproduction. No previous centerline, trial
phrase, number of groups or expected number of spaces is input to this module.
"""
import numpy as np
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def band(rawA,rawB,coeff):
    # Search strip includes the beginnings and endings of both proposed spans.
    y,x=np.mgrid[220:470,760:2976]
    design=np.stack([np.ones_like(x),x,y,x*x,x*y,y*y],-1)
    u,v=np.rint(design@np.array(coeff)).astype(int).transpose(2,0,1)
    return np.stack((rawA[y,x],rawB[3299-u,v])).astype(float)
def read():
    a=np.fromfile(ROOT/'memo.jpg.raw','u1').reshape(970,2976,3)[:,:,0]
    b=np.fromfile(ROOT/'fig81.jpg.raw','u1').reshape(3300,2200,3)[:,:,0]
    return band(a,b,json.loads((ROOT/'mapping.json').read_text()))
def smooth(x,r):
    z=np.pad(x,[(0,0)]*(x.ndim-1)+[(r+1,r)],mode='edge').cumsum(-1,dtype=float)
    return (z[...,2*r+1:]-z[...,:-2*r-1])/(2*r+1)
def filt(img,r,d,w):
    # Vertical center-surround, computed on columns of constant x.
    center=smooth(img.T,r).T
    sides=smooth(img.T,w).T
    return (np.roll(sides,d,axis=0)+np.roll(sides,-d,axis=0))/2-center
def trace(img,factor=1.):
    # Dynamic programming along x. Any y in 270..420 is allowed, with no anchors.
    diff=filt(img,11,29,5)
    z=smooth(diff[50:201],12)
    z=z/np.std(z)
    at=np.arange(0,z.shape[1],8)
    Y=np.arange(len(z))
    penalty=0.115*factor*(Y[:,None]-Y[None,:])**2
    best=np.zeros(len(z))
    back=[]
    for ix in at:
        state=best[:,None]-penalty
        back.append(state.argmax(0))
        best=state.max(0)+z[:,ix]
    nodes=[best.argmax()]
    for choices in back[:0:-1]:nodes.append(choices[nodes[-1]])
    return smooth(np.interp(np.arange(img.shape[1]),at,nodes[::-1]),12)+50
def prof(img,track,r=12,d=29,w=5):
    v=filt(img,r,d,w)
    return v[track.round().astype(int),np.arange(v.shape[1])]
def spectral(p,a=820,b=2930):
    # Frequency scan including a range well beyond the expected pitch.
    xs=np.arange(a,b)
    pitch=np.arange(25,55,.025)
    s=(p-smooth(p,50))[xs-760]
    spec=np.exp(2j*np.pi*xs[None,:]/pitch[:,None])@s
    peak=abs(spec).argmax()
    h=pitch[peak]
    phase=np.angle(spec[peak])*h/(2*np.pi)
    return h,phase,abs(spec[peak])/np.median(abs(spec))
def grid(p,kind='global'):
    h,phase,power=spectral(p)
    loc=phase+h*np.arange(0,135)
    x=loc[(loc>780)&(loc<2960)]
    if kind=='split':
        for a,b in ((820,1630),(1700,2930)):
            h0,phi,_=spectral(p,a,b)
            take=x<1665 if a==820 else x>=1665
            x[take]=phi+np.rint((x[take]-phi)/h0)*h0
    return x
def threshold(v):
    # Globally optimal 1D split (Otsu / 2-means); unrounded observations.
    z=np.sort(v); n=len(z); k=np.arange(1,n); l=z.cumsum()[:-1]/k;u=(z.sum()-z.cumsum()[:-1])/(n-k)
    i=(k*(n-k)*(l-u)**2).argmax()
    return (z[i]+z[i+1])*.5
def groups(x,p,r=12):
    v=smooth(p,r)[np.rint(x).astype(int)-760]
    t=threshold(v)
    return v,t,''.join('X' if y>t else '-' for y in v)
if __name__=='__main__':
 for im in read():
    yc=trace(im)
    print('trace',np.round(yc[::100]+220,1))
    p=prof(im,yc)
    print('pitch',spectral(p),spectral(p,820,1630),spectral(p,1700,2930))
    for kind in ('global','split'):
        x=grid(p,kind)
        v,t,bits=groups(x,p)
        print(kind,'cut',round(t,2),bits)
        print(' '.join(f'{a:.0f}/{b:.1f}' for a,b in zip(x,v)))

