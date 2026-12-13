"""Cut chosen sprites out of the grey AI sheet (full_sheet.png) with clean alpha."""
import numpy as np, cv2
from PIL import Image
SHEET=None
def load(path):
    global SHEET; SHEET=np.array(Image.open(path).convert('RGB'))
def cut(box,pad=4):
    x0,y0,x1,y1=box; x0=max(0,x0-pad);y0=max(0,y0-pad);x1+=pad;y1+=pad
    sub=SHEET[y0:y1,x0:x1].astype(int)
    mx,mn=sub.max(2),sub.min(2)
    bgish=((mx-mn)<14)&(mx>58)&(mx<135)                         # flat grey background and its soft shadows
    h,w=bgish.shape; seed=np.zeros((h+2,w+2),np.uint8)
    flood=np.zeros((h,w),bool)
    # flood from the border through background-like pixels only
    from collections import deque
    q=deque([(y,x) for y in range(h) for x in (0,w-1)]+[(y,x) for x in range(w) for y in (0,h-1)])
    for y,x in q: flood[y,x]=bgish[y,x]
    q=deque([(y,x) for (y,x) in q if bgish[y,x]])
    while q:
        y,x=q.popleft()
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            Y,X=y+dy,x+dx
            if 0<=Y<h and 0<=X<w and not flood[Y,X] and bgish[Y,X]: flood[Y,X]=True;q.append((Y,X))
    obj=(~flood).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(obj,8)
    if n>1:
        k=1+np.argmax(st[1:,4]); obj=(lab==k).astype(np.uint8)
    obj=cv2.morphologyEx(obj,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    rgba=np.dstack([sub.astype(np.uint8),obj*255])
    ys,xs=np.where(obj); return rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]

def hexagon(rgba):
    """Corners of an isometric box sprite: top, upper-left/right, inner, lower-left/right, bottom."""
    m=rgba[:,:,3]>0; h,w=m.shape
    ys,xs=np.where(m)
    def col(x): c=np.where(m[:,x])[0]; return c.min(),c.max()
    xl=xs.min()+1; xr=xs.max()-1
    ul=(xl,col(xl)[0]); ll=(xl,col(xl)[1]); ur=(xr,col(xr)[0]); lr=(xr,col(xr)[1])
    ty=ys.min(); tx=int(np.median(np.where(m[ty])[0])); top=(tx,ty)
    by=ys.max(); bx=int(np.median(np.where(m[by])[0])); bot=(bx,by)
    inner=(ul[0]+ur[0]-top[0], ul[1]+ur[1]-top[1])
    return dict(top=top,ul=ul,ur=ur,inner=inner,ll=ll,lr=lr,bot=bot)

def warp_quad(src,quad_src,quad_dst,size):
    """perspective-map src's quad onto quad_dst in a canvas of size (w,h); returns RGBA with only that quad"""
    M=cv2.getPerspectiveTransform(np.float32(quad_src),np.float32(quad_dst))
    out=cv2.warpPerspective(src,M,size,flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    mask=np.zeros((size[1],size[0]),np.uint8); cv2.fillConvexPoly(mask,np.int32(np.round(quad_dst)),255)
    out[:,:,3]=np.minimum(out[:,:,3],mask)
    return out

def over(dst,src):
    a=src[:,:,3:4].astype(float)/255
    dst[:,:,:3]=(src[:,:,:3]*a+dst[:,:,:3]*(1-a)).astype(np.uint8); dst[:,:,3]=np.maximum(dst[:,:,3],src[:,:,3]); return dst
