"""In-between frames from depth. Each target pixel is put back in 3D, then looked up in the rendered frames on both sides."""
import numpy as np, cv2, sys, os
from math import *
def basis(pose):
    pos,tgt,lens,ev,k=pose; p=np.array(pos,float); f=np.array(tgt,float)-p; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); return p,np.stack([r,np.cross(r,f),f]),lens
def rays(w,h,lens):
    fpx=lens/36*w; x,y=np.meshgrid(np.arange(w)+.5-w/2,np.arange(h)+.5-h/2); return np.stack([x/fpx,-y/fpx,np.ones_like(x)],-1).astype('f4')
def project(P,pose,w,h):
    p,R,lens=basis(pose); q=(P-p.astype('f4'))@R.T.astype('f4'); z=np.maximum(q[...,2],1e-3); fpx=lens/36*w
    return (q[...,0]/z*fpx+w/2-.5).astype('f4'),(-q[...,1]/z*fpx+h/2-.5).astype('f4'),q[...,2]
def world(D,pose):
    h,w=D.shape; p,R,lens=basis(pose); return (rays(w,h,lens)*D[...,None])@R.astype('f4')+p.astype('f4')
def lookup(P,pose,img,D):
    h,w=D.shape; x,y,z=project(P,pose,w,h)
    c=cv2.remap(img,x,y,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    # visible there only if the depth stored at that very pixel agrees; pixels beside a nearer edge carry some of its colour, so count them less
    near=cv2.remap(D,x,y,cv2.INTER_NEAREST,borderValue=0); lo=cv2.remap(cv2.erode(D,np.ones((3,3))),x,y,cv2.INTER_NEAREST,borderValue=0)
    ok=(z>.03)&(x>=0)&(y>=0)&(x<=w-1)&(y<=h-1)&(abs(near-z)<.02*z+.01); ok=ok*np.where(lo<z*.965,.03,1.)
    return c,ok.astype('f4'),np.where(near>z*.98,1.,.01)
def tween(D,pose,a,b,u):
    """a, b: (pose, float image, depth). u: 0 at a, 1 at b"""
    if u<=0 or u>=1: return (a if u<=0 else b)[1],0.
    P=world(D,pose); ca,va,fa=lookup(P,*a); cb,vb,fb=lookup(P,*b)
    va,vb=[cv2.min(cv2.GaussianBlur(v,(0,0),.8),v*1.0+.0) for v in (va,vb)]
    wa=(1-u)*(va+1e-4*fa); wb=u*(vb+1e-4*fb); s=wa+wb; bad=float(((va+vb)<.02).mean())
    return (ca*(wa/s)[...,None]+cb*(wb/s)[...,None]),bad
def splat(pose,srcs,w,h):
    """Depth of the new view, from the depths of the rendered frames on both sides."""
    Z=np.full(w*h,1e9,'f4')
    for ps,_,D in srcs:
        x,y,z=project(world(D,ps),pose,w,h); ok=(z>.03).ravel(); x=x.ravel()[ok]; y=y.ravel()[ok]; z=z.ravel()[ok].astype('f4')
        o=np.argsort(-z,kind='stable'); x,y,z=x[o],y[o],z[o]                    # nearest is written last, so it wins
        T=np.full(w*h,1e9,'f4')
        for fx in (np.floor,np.ceil):
            for fy in (np.floor,np.ceil):
                i=fx(x).astype(int); j=fy(y).astype(int); k=(i>=0)&(j>=0)&(i<w)&(j<h); U=np.full(w*h,1e9,'f4'); U[j[k]*w+i[k]]=z[k]; T=np.minimum(T,U)
        Z=np.minimum(Z,T)
    Z=Z.reshape(h,w); k3=np.ones((3,3)); bg=cv2.erode(cv2.dilate(np.where(Z>1e8,0,Z),k3),k3); Z=np.where(Z>1e8,bg,Z)
    for _ in range(12):                                                         # wider holes take the farther neighbour
        m=Z<=0
        if not m.any(): break
        Z=np.where(m,cv2.dilate(Z,k3),Z)
    return np.where(Z<=0,60000,Z).astype('f4')
