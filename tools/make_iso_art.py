"""Pixel art for the isometric cellar, drawn procedurally on the exact template geometry.

Drawn at 1x (cell 68x34, low wall 32 px) with every pixel decided explicitly, then saved at 2x
(nearest neighbour) so the files match assets/templates (136x68 tiles, 136x132 blocks).
Run from the repo root:  python3 -I tools/make_iso_art.py
"""
import numpy as np
from PIL import Image
OUT='assets/iso/'
TW,TH,WH=68,34,32
BH=TH+WH                                   # block canvas height (66)

def rng(seed): return np.random.default_rng(seed)
def hexc(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)

# ---- palette: warm, torch-lit cellar stone, as in the painted scenes -------------------------------
STONE  =[hexc('#665646'),hexc('#72604c'),hexc('#5c4e42'),hexc('#7a6650'),hexc('#625348'),hexc('#6e5a48')]
MORTAR =hexc('#1f1816')
FLOOR  =[hexc('#4f4038'),hexc('#57473c'),hexc('#4a3c35'),hexc('#5c4a3e'),hexc('#534339')]
FMORTAR=hexc('#211a18')
MOSS   =[hexc('#5a6a32'),hexc('#6b7a3a'),hexc('#4a5a2a')]
WOOD   =hexc('#9a6438'); WOOD_D=hexc('#5e3a1e'); WOOD_L=hexc('#c08650'); IRON=hexc('#3c3a3e'); IRON_L=hexc('#6c6a70')
GOLD_D =hexc('#7a5a26'); GOLD_L=hexc('#ffd27a'); GLOW=hexc('#ff9c3a')

def save(arr,name):
    a=np.clip(arr,0,255).astype('uint8'); im=Image.fromarray(a,'RGBA')
    im.resize((im.size[0]*2,im.size[1]*2),Image.NEAREST).save(OUT+name)

def lat(X,Y,topx,topy,w=TW,h=TH):
    """pixel -> lattice coords (a,b) inside a diamond whose top vertex is (topx,topy)"""
    u=(X-topx)/(w/2); v=(Y-topy)/(h/2); return (u+v)/2,(v-u)/2

def grid(Wd,Ht):
    Y,X=np.mgrid[0:Ht,0:Wd].astype(float); return X+.5,Y+.5

# ---- floor tile -------------------------------------------------------------------------------------
def floor_tile(seed,seal=None):
    r=rng(seed); img=np.zeros((TH,TW,4)); X,Y=grid(TW,TH); a,b=lat(X,Y,TW/2,0)
    inside=(a>=0)&(a<1)&(b>=0)&(b<1)
    slab_col={(i,j):FLOOR[r.integers(len(FLOOR))]*(0.92+0.16*r.random()) for i in range(2) for j in range(2)}
    noise=r.random((TH,TW))
    for y in range(TH):
        for x in range(TW):
            if not inside[y,x]: continue
            A,B=a[y,x],b[y,x]; i,j=int(A*2),int(B*2); fa,fb=A*2-i,B*2-j
            c=slab_col[(i,j)].copy()
            c*=0.94+0.12*noise[y,x]
            if fa<0.10 or fb<0.10: c=c*1.12                     # lit upper-left lip of each slab
            if fa>0.90 or fb>0.90: c=c*0.82
            # mortar on this tile's own upper edges and the inner cross; the lower edges belong to the neighbours
            if (A*TW/2<1.6 and True) or (B*TW/2<1.6) or abs(A-.5)*TW/2<0.8 or abs(B-.5)*TW/2<0.8: c=FMORTAR*(0.9+0.2*noise[y,x])
            if r.random()<0.012: c=c*0.7                          # specks
            img[y,x,:3]=c; img[y,x,3]=255
    if seal is not None:
        lit=seal=='lit'
        for y in range(TH):
            for x in range(TW):
                if not inside[y,x]: continue
                A,B=a[y,x]-.5,b[y,x]-.5; d=np.hypot(A,B)
                ang=np.arctan2(B,A)
                ring=abs(d-0.34)<0.035 or abs(d-0.25)<0.022
                spoke=d<0.25 and d>0.08 and min(abs(((ang/(np.pi/3))%1)-0.5),0.5)>0.44
                hub=d<0.06
                if ring or spoke or hub:
                    img[y,x,:3]=GOLD_L if lit else GOLD_D*(0.9+0.2*r.random())
                elif lit and d<0.46:
                    k=max(0,1-abs(d-0.30)/0.16)*0.55
                    img[y,x,:3]=img[y,x,:3]*(1-k)+GLOW*k
    return img

# ---- blocks (wall, door, crate) ---------------------------------------------------------------------
def faces(X,Y,cx,bottom,w,h,height):
    """classify pixels of a block whose footprint bottom corner is (cx,bottom)"""
    left=(cx-w/2,bottom-h/2); right=(cx+w/2,bottom-h/2)
    # SW face: from left vertex to bottom vertex, lifted by height
    sL=(X-left[0])/(w/2); eL=left[1]+(h/2)*sL; tL=(eL-Y)/height
    inL=(sL>=0)&(sL<=1)&(tL>=0)&(tL<=1)
    sR=(X-cx)/(w/2); eR=bottom-(h/2)*sR; tR=(eR-Y)/height
    inR=(sR>=0)&(sR<=1)&(tR>=0)&(tR<=1)
    a,b=lat(X,Y,cx,bottom-h-height,w,h); inT=(a>=0)&(a<1)&(b>=0)&(b<1)
    return (inL,sL,tL),(inR,sR,tR),(inT,a,b)

def wall_block(seed,kind='plain',door=None,door_open=False):
    r=rng(seed); img=np.zeros((BH,TW,4)); X,Y=grid(TW,BH)
    (inL,sL,tL),(inR,sR,tR),(inT,a,b)=faces(X,Y,TW/2,BH,TW,TH,WH)
    brick={}
    def bcol(key):
        if key not in brick: brick[key]=STONE[r.integers(len(STONE))]*(0.88+0.2*r.random())
        return brick[key]
    noise=r.random((BH,TW))
    moss=np.zeros((BH,TW))
    if kind=='moss':
        for _ in range(7):                                       # soft clumps near the top + drips
            cx_,cy_=r.uniform(0,TW),r.uniform(10,34); rad=r.uniform(4,9)
            moss=np.maximum(moss,np.clip(1-np.hypot(X-cx_,(Y-cy_)*1.4)/rad,0,1))
        for _ in range(5):
            dx=r.uniform(4,TW-4); top=r.uniform(16,30); ln=r.uniform(6,18)
            moss=np.maximum(moss,np.where((abs(X-dx)<0.9)&(Y>top)&(Y<top+ln),0.9,0))
    for y in range(BH):
        for x in range(TW):
            n=noise[y,x]; c=None
            for (inF,s,t,face,shade) in ((inL,sL,tL,'L',0.95),(inR,sR,tR,'R',0.64)):
                if not inF[y,x]: continue
                S,T=s[y,x],t[y,x]; row=int(T*4); off=0.25 if row%2 else 0.0
                fs=(S*2+off)%1; ft=T*4-row
                # mortar: 1px course lines and brick joints (joints line up across neighbouring cells)
                if ft*8<1.05 or fs*17<1.05: c=MORTAR*(0.85+0.3*n)
                else:
                    c=bcol((face,row,int(S*2+off)))*(0.93+0.12*n)
                    if ft*8>6.8: c=c*1.13                          # lit top edge of each brick (light from above)
                    if fs*17<2.2: c=c*0.9
                c=c*shade
                # door
                if door==face:
                    dS=abs(S-0.5)/0.21; archTop=0.60+0.22*np.sqrt(max(0,1-dS**2)) if dS<1 else -1
                    if dS<1 and T<archTop:
                        if door_open: c=hexc('#0c0809')*(0.8+0.4*(T/archTop))
                        else:
                            pl=int((S-0.29)/0.42*4); fp=((S-0.29)/0.42*4)%1
                            c=(WOOD if pl%2 else WOOD*0.9)*(0.9+0.15*n)*shade
                            if fp<0.12: c=WOOD_D*shade
                            if abs(T-0.18)<0.04 or abs(T-0.48)<0.04: c=IRON*shade
                            if abs(S-0.60)<0.025 and abs(T-0.33)<0.05: c=IRON_L
                    elif dS<1.25 and T<archTop+0.10 and dS>=1 or (dS<1.25 and archTop<T<archTop+0.1):
                        c=hexc('#a89880')*shade*(0.9+0.15*n)       # stone frame of the arch
                break
            if c is None and inT[y,x]:
                A,B=a[y,x],b[y,x]; c=bcol(('T',int(A*2)))*1.10*(0.94+0.1*n)
                if (A*2)%1<0.06 and A>0.1: c=MORTAR                 # joint between the two cap stones
                if A<0.05 or B<0.05: c=c*1.15                       # lit upper edges of the cap
                if A>0.95 or B>0.95: c=c*0.8
            if c is None: continue
            if moss[y,x]>0.35 and r.random()<moss[y,x]: c=MOSS[r.integers(3)]*(0.85+0.3*n)*(1.0 if inT[y,x] or inL[y,x] else 0.75)
            img[y,x,:3]=c; img[y,x,3]=255
    if kind=='cracked':                                          # a dark crack wandering down the left face
        s=r.uniform(.25,.75); t=.95
        while t>.05:
            x=int(s*TW/2); y=int(BH-TH/2+(TH/2)*s-t*WH)
            if 0<=y<BH and 0<=x<TW and img[y,x,3]: img[y,x,:3]=MORTAR*0.8
            t-=0.03; s+=r.choice([-1,0,1])*0.03
    return img

def crate(seed,lit=False):
    r=rng(seed); img=np.zeros((BH,TW,4)); X,Y=grid(TW,BH); ins=0.12
    w=TW*(1-2*ins); h=TH*(1-2*ins); bottom=BH-TH*ins; hgt=23
    (inL,sL,tL),(inR,sR,tR),(inT,a,b)=faces(X,Y,TW/2,bottom,w,h,hgt)
    noise=r.random((BH,TW))
    for y in range(BH):
        for x in range(TW):
            n=noise[y,x]; c=None
            for inF,s,t,shade in ((inL,sL,tL,1.0),(inR,sR,tR,0.72)):
                if not inF[y,x]: continue
                S,T=s[y,x],t[y,x]
                pl=int(T*3); ft=T*3-pl
                c=WOOD*(0.82+0.12*n)*(1.0 if pl%2 else 0.9)
                if ft<0.10: c=WOOD_D
                if ft>0.85: c=c*1.12
                if abs(S-T)<0.075 or abs(S-(1-T))<0.075: c=WOOD_L*1.02*(0.92+0.1*n)
                elif abs(S-T)<0.11 or abs(S-(1-T))<0.11: c=WOOD_D*1.05   # X brace
                if S<0.08 or S>0.92 or T<0.1 or T>0.9: c=WOOD_D*(1.0+0.15*n)          # frame
                if (S<0.08 or S>0.92) and (T<0.12 or T>0.88): c=IRON_L                 # corner nails
                c=c*shade; break
            if c is None and inT[y,x]:
                A,B=a[y,x],b[y,x]; pl=int(A*4); fa=A*4-pl
                c=WOOD_L*(0.86+0.12*n)*(1.0 if pl%2 else 0.94)
                if fa<0.12: c=WOOD_D*1.1
                if A<0.06 or B<0.06 or A>0.94 or B>0.94: c=WOOD_D*1.2
            if c is None: continue
            if lit: c=c*0.85+GLOW*0.18
            img[y,x,:3]=c; img[y,x,3]=255
    return img

for i in range(4): save(floor_tile(10+i),f'floor_{i}.png')
save(floor_tile(20,'dim'),'seal_dim.png'); save(floor_tile(20,'lit'),'seal_lit.png')
for i,kind in enumerate(['plain','plain','moss','cracked']): save(wall_block(30+i,kind),f'wall_{i}.png')
for face in ('L','R'):
    nm={'L':'sw','R':'se'}[face]
    save(wall_block(40,'plain',face,False),f'door_{nm}_closed.png'); save(wall_block(40,'plain',face,True),f'door_{nm}_open.png')
save(crate(50),'crate.png'); save(crate(50,True),'crate_lit.png')
print('ok')
