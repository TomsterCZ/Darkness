"""Build template-exact sprites (assets/cellar_v2) from the grey AI sheet darkness_v2_grey/full_sheet.png.
Each source sprite is cut out, its isometric corners found, and every face is perspective-mapped onto
the matching face of the template geometry (assets/templates), so the result tiles exactly.
Usage: python3 -I tools/build_v2_pack.py assets/cellar_v2_source/full_sheet.png
"""
import sys, os, numpy as np, cv2
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); import v2_extract as V
V.load(sys.argv[1]); OUT='assets/cellar_v2/'; os.makedirs(OUT,exist_ok=True)
save=lambda a,n: Image.fromarray(a,'RGBA').save(OUT+n+'.png')
add=lambda p,q:(p[0]+q[0],p[1]+q[1])
# template geometry (2x)
TOP,RIGHT,BOT,LEFT=(68,0),(136,34),(68,68),(0,34)                      # floor diamond / wall cap
def box_dst(inset,height,cw=136,ch=132,th=68):
    w=cw*(1-2*inset); h=th*(1-2*inset); b=(cw/2,ch-th*inset)
    L=(b[0]-w/2,b[1]-h/2); R=(b[0]+w/2,b[1]-h/2); T=(b[0],b[1]-h)
    up=lambda p:(p[0],p[1]-height)
    return dict(top=[up(T),up(R),up(b),up(L)],left=[up(L),up(b),b,L],right=[up(b),up(R),R,b])

def flatten(t,keep=0.25):
    # the sheet lights every tile from its own centre; even that out so a floor of tiles has no grid of hot spots
    rgb=t[:,:,:3].astype(np.float32); m=(t[:,:,3]>0).astype(np.float32)
    lum=rgb.mean(2); k=(0,0); sig=14
    num=cv2.GaussianBlur(lum*m,k,sig); den=cv2.GaussianBlur(m,k,sig)+1e-6; low=num/den
    target=(lum*m).sum()/m.sum(); gain=np.clip(target/np.maximum(low,1),0.6,1.6)
    gain=keep+(1-keep)*gain
    out=t.copy(); out[:,:,:3]=np.clip(rgb*gain[...,None],0,255).astype(np.uint8); return out

def floor_tile(box,flat=True):
    a=V.cut(box); H=V.hexagon(a)
    t=V.warp_quad(a,[H['top'],H['ur'],H['inner'],H['ul']],[TOP,RIGHT,BOT,LEFT],(136,68))
    return flatten(t) if flat else t

def top_square(H):
    # the sheet's wall slabs are 3 bricks long and 2 deep; use a square 2x2-brick part of the cap so
    # bricks keep their shape on the square cell
    T,UR,I,UL=H['top'],H['ur'],H['inner'],H['ul']
    lu=np.hypot(UL[0]-T[0],UL[1]-T[1]); lr=np.hypot(UR[0]-T[0],UR[1]-T[1])
    if lu>lr*1.2:
        f=lr/lu; UL2=(T[0]+(UL[0]-T[0])*f,T[1]+(UL[1]-T[1])*f); I2=(UR[0]+(I[0]-UR[0])*f,UR[1]+(I[1]-UR[1])*f); return [T,UR,I2,UL2]
    if lr>lu*1.2:
        f=lu/lr; UR2=(T[0]+(UR[0]-T[0])*f,T[1]+(UR[1]-T[1])*f); I2=(UL[0]+(I[0]-UL[0])*f,UL[1]+(I[1]-UL[1])*f); return [T,UR2,I2,UL]
    return [T,UR,I,UL]

def block(box,dst,keep_rows=None):
    a=V.cut(box); H=V.hexagon(a); side=H['bot'][1]-H['inner'][1]
    hc=side if keep_rows is None else side*keep_rows
    out=np.zeros((132,136,4),np.uint8)
    for face,src in (('left',[H['ul'],H['inner'],add(H['inner'],(0,hc)),add(H['ul'],(0,hc))]),
                     ('right',[H['inner'],H['ur'],add(H['ur'],(0,hc)),add(H['inner'],(0,hc))]),
                     ('top',top_square(H))):
        V.over(out,V.warp_quad(a,src,dst[face],(136,132)))
    return out

def face_point(face,s,t,h=64):
    if face=='se': x=68+68*s; yb=132-34*s
    else:          x=68*s;    yb=98+34*s
    return (x,yb-h*t)

def on_face(base,art,face,s0,s1,t0,t1):
    h,w=art.shape[:2]
    src=np.float32([[0,0],[w,0],[0,h]]); dst=np.float32([face_point(face,s0,t1),face_point(face,s1,t1),face_point(face,s0,t0)])
    M=cv2.getAffineTransform(src,dst); layer=cv2.warpAffine(art,M,(136,132),flags=cv2.INTER_AREA,borderValue=(0,0,0,0))
    return V.over(base.copy(),layer)

WALL=box_dst(0,64); CRATE=box_dst(.12,46)
floors={'stone':(12,14,108,86),'cracked':(116,14,214,86),'worn':(220,14,320,86),'moss':(326,14,424,86),'stone2':(642,14,740,86),'stone3':(748,14,846,86)}
for n,b in floors.items(): save(floor_tile(b),'floor_'+n)
save(floor_tile((218,98,310,168),False),'seal_off'); save(floor_tile((311,98,404,168),False),'seal_on')
walls={'stone':(376,182,448,302),'vine':(540,186,614,302)}
built={}
for n,b in walls.items(): built[n]=block(b,WALL,keep_rows=0.75); save(built[n],'wall_'+n)
save(block((12,1004,72,1072),CRATE),'crate_wood'); save(block((72,1004,132,1072),CRATE),'crate_wood2'); save(block((132,1004,194,1072),CRATE),'crate_iron')
dc=V.cut((3,762,84,868)); do=V.cut((88,762,172,868))
for f in ('se','sw'):
    save(on_face(built['stone'],dc,f,.17,.83,0,1.0),f'door_{f}_closed'); save(on_face(built['stone'],do,f,.17,.87,0,1.0),f'door_{f}_open')
tw=V.cut((10,416,98,568)); g=tw[:,:,:3].astype(int).sum(2)*(tw[:,:,3]>0); fy,fx=np.unravel_index(np.argmax(g),g.shape)
torch=tw[max(0,fy-14):fy+30,max(0,fx-13):fx+13].copy()
# keep only the bright flame + dark iron bracket, not the wall bricks around it
tt=torch[:,:,:3].astype(int); lum=tt.sum(2); sat=tt.max(2)-tt.min(2)
torch[:,:,3]=np.where((lum>520)|((lum<150)&(torch[:,:,3]>0)),255,0).astype(np.uint8)
for f in ('se','sw'): save(on_face(built['stone'],torch,f,.34,.66,.12,1.0),f'torch_{f}')
k=V.cut((860,1014,914,1064)); save(k,'key')
print('ok', sorted(os.listdir(OUT)))
