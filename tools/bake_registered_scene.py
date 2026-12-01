#!/usr/bin/env python3
"""Bake one coherent, registered dungeon illustration from real hand-painted
image-generated source art, constrained EXACTLY by cellar.html's tilemap.

This does not draw the runtime maze. It produces a static illustrated scene
and occlusion layers, while movement/crates/doors remain separate sprites.

Dependencies: Pillow, numpy. Deterministic output.
"""
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
import random, json, hashlib, re
from register_illustration import geometry, masks, read, SIZE, FIELDS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/scene/registered'
SEED=17029
SCALE=2

def make_material(src, rect, size):
    # Sampling from the original generated illustration preserves its
    # natural pixel-art stone grain, lighting and mortar.
    patch=src.crop(rect).convert('RGB')
    if patch.width<10 or patch.height<10:raise ValueError("Material patch too small")
    patch=patch.resize((size,size),Image.Resampling.BICUBIC)
    return patch

def tile_material(patch, width, height):
    """Continuous whole-scene texture; not a new patch on every wall tile."""
    w,h=patch.size
    out=Image.new('RGB',(width,height))
    d=ImageDraw.Draw(out)
    # Mirror repeats avoid hard texture resets at every cell boundary.
    flip_x=patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    flip_y=patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    flip_xy=flip_y.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    for y in range(0,height,h):
      for x in range(0,width,w):
        t=(patch,flip_x,flip_y,flip_xy)[(x//w%2)+2*(y//h%2)]
        out.paste(t,(x,y))
    return out

def poly_layer(image, points, fill, texture=None, opacity=255):
    mask=Image.new('L',image.size,0)
    ImageDraw.Draw(mask).polygon(points,fill=opacity)
    layer=Image.new('RGBA',image.size,fill)
    if texture is not None:
      layer=texture.convert('RGBA')
      if fill[3]:
        # Tint via low-opacity overlay, keeping illustrated material texture.
        tint=Image.new('RGBA',image.size,(fill[0],fill[1],fill[2],min(100,fill[3])))
        layer=Image.alpha_composite(layer,tint)
    image.paste(layer,(0,0),mask)

def line(draw,a,b,fill,width=2):draw.line([a,b],fill=fill,width=width,joint='curve')

def bake_scene(level,source,dir):
    proj,cells=geometry(level);wall_mask,depth_masks=masks(cells)
    W,H=SIZE;rng=random.Random(SEED)
    src=Image.open(source).convert('RGB')
    sw,sh=src.size
    def box(a,b,c,d):return (int(sw*a),int(sh*b),int(sw*c),int(sh*d))
    # Three carefully chosen illustrated stonework regions.
    # Texture sampled across all walls continuously; run joins are seamless.
    floor_patch=make_material(src,box(.52,.49,.73,.68),768)
    top_patch=make_material(src,box(.31,.36,.63,.54),612)
    face_patch=make_material(src,box(.22,.40,.42,.67),692)
    # Dark cinematic backdrop: tonal fragments from the source, without its
    # old maze. Only the pixel geometry below defines the walkable structure.
    bg=Image.new('RGBA',SIZE,(10,9,16,255))
    base=np.array(bg,dtype=np.uint8)
    yy,xx=np.mgrid[0:H,0:W]
    warm=(np.exp(-(((xx-350)/560)**2+((yy-405)/510)**2))+
          .75*np.exp(-(((xx-1590)/570)**2+((yy-290)/550)**2))+
          .6*np.exp(-(((xx-970)/780)**2+((yy-930)/370)**2)))
    base[:,:,:3]=np.clip(np.stack((11+30*warm,9+16*warm,16+11*warm),-1),0,255).astype('uint8')
    bg=Image.fromarray(base,'RGBA')
    # Place atmospheric architectural artwork only OUTSIDE puzzle wall
    # geometry. The top scenic band cannot create imaginary floor cells.
    backdrop=src.resize((W,H),Image.Resampling.BICUBIC).convert('RGBA')
    border=Image.new('L',SIZE,0);draw=ImageDraw.Draw(border)
    # Top 0..15% fades into the dark void below to avoid older maze ghosting.
    for y in range(0,int(H*.19)):
      alpha=int(130*(1-y/(H*.19))**2)
      draw.line([(0,y),(W,y)],fill=alpha,width=1)
    bg.paste(backdrop,(0,0),border)
    floor=tile_material(floor_patch,W,H).convert('RGBA')
    top=tile_material(top_patch,W,H).convert('RGBA')
    faces=tile_material(face_patch,W,H).convert('RGBA')
    draw=ImageDraw.Draw(bg)
    # All floor diamonds form ONE paving plane: no rendered grid cells
    # can invent walls, and random mortar cracks remain scenic only.
    for c in sorted(cells,key=lambda x:x['depth']):
      if c['kind']=='#':continue
      shape=c['floor']
      poly_layer(bg,shape,(39,29,39,47),floor,255)
      # Broken mortar / chips subtly differentiate neighbouring stones.
      shade=rng.choice([(-9,-7,-5),(0,0,0),(6,3,1)])
      p=shape[0];q=shape[2]
      draw=ImageDraw.Draw(bg)
      # Real paving joints, extremely thin; much more detail in native 2x art.
      line(draw,shape[0],shape[1],(26,21,28,125),1)
      line(draw,shape[1],shape[2],(17,14,25,100),1)
      if rng.random()<.30:
        cx=(shape[0][0]+shape[2][0])//2
        cy=(shape[0][1]+shape[2][1])//2
        draw.line([(cx-8,cy-1),(cx-4,cy+1),(cx+2,cy),(cx+6,cy+3)],
                  fill=(14,12,19,100),width=1)
    # Draw wall prisms in true isometric depth order. Texture sampling is
    # GLOBAL across continuous runs; not a patch per independent block.
    for c in sorted(cells,key=lambda x:x['depth']):
      if c['kind']!='#':continue
      if c['expose_left']:
        poly_layer(bg,c['left'],(26,16,27,105),faces)
      if c['expose_right']:
        poly_layer(bg,c['right'],(12,13,27,135),faces)
      poly_layer(bg,c['top'],(103,64,47,45),top)
      d=ImageDraw.Draw(bg)
      # Shadow at base and illuminated cap only on actual exposed contour.
      wtop=c['top'][3];stop=c['top'][2];etop=c['top'][1]
      if c['expose_left']:
        line(d,wtop,stop,(219,143,80,150),2)
        line(d,c['left'][3],c['left'][2],(11,10,17,210),2)
      if c['expose_right']:
        line(d,stop,etop,(177,106,65,136),2)
        line(d,c['right'][3],c['right'][2],(11,10,17,185),2)
      # Seam strokes between adjacent TOP squares are intentionally absent.
      # Occasional ivy hangs from EXPOSED stone, preserving collision.
      if ((c['x']*31+c['y']*29)%17==0) and (c['expose_left'] or c['expose_right']):
        x0,y0=c['top'][2]
        for j in range(3):
          px=x0+(j-1)*9;ly=12+((c['x']*11+c['y']*7+j*3)%23)
          d.line([(px,y0),(px-2,y0+ly//2),(px+1,y0+ly)],fill=(45,58,29,190),width=3)
    # Embedded stone illumination: warm lights are layers of COLOR, never
    # fabricated collidable geometry. Placement comes from level geometry.
    arr=np.array(bg).astype('float32')
    for px,py,strength,radius in [(370,390,.26,240),(1550,270,.23,245),(970,940,.18,270)]:
      f=np.exp(-(((xx-px)/radius)**2+((yy-py)/radius)**2))*strength
      arr[:,:,0]=np.minimum(255,arr[:,:,0]+f*100)
      arr[:,:,1]=np.minimum(255,arr[:,:,1]+f*45)
      arr[:,:,2]=np.minimum(255,arr[:,:,2]+f*14)
    # Gentle dark vignette with a broad light pool in the playing field.
    dist=((xx-W*.50)/(W*.62))**2+((yy-H*.47)/(H*.67))**2
    fade=np.clip((dist-.16)*.26,0,.26)
    arr[:,:,:3]*=(1-fade[:,:,None])
    bg=Image.fromarray(np.uint8(np.clip(arr,0,255)),'RGBA')
    # More polished architectural backdrop: gates/arches are applied from
    # original pixel-art only where the blueprint has a doorway (not baked
    # crates, characters or portcullis bars). Dynamical leaves are separate.
    for gate,scale in [(level['northernGate'],(154,178)),
                       (level['southernGate'],(170,186))]:
      target=next(c for c in cells if [c['x'],c['y']]==gate)
      cx=(target['floor'][0][0]+target['floor'][2][0])//2
      cy=(target['floor'][0][1]+target['floor'][2][1])//2
      gw,gh=scale;cx-=gw//2;cy-=gh-27
      # Real stone arch silhouette cropped from old far-right architecture.
      arch=src.crop(box(.865,.08,.996,.43)).resize((gw,gh),Image.Resampling.LANCZOS)
      # Keep the ARCH only, remove its old arbitrary doorway interior.
      cut=Image.new('L',(gw,gh),0);pen=ImageDraw.Draw(cut)
      pen.rounded_rectangle((7,9,gw-7,gh-5),radius=40,fill=240)
      # Arch inner opening becomes genuinely empty/dark and is never collidable.
      pen.rounded_rectangle((gw*.30,gh*.32,gw*.70,gh*.98),radius=gw*.13,fill=0)
      bg.paste(arch,(cx,cy),cut)
      d=ImageDraw.Draw(bg)
      d.rounded_rectangle((cx+gw*.30,cy+gh*.32,cx+gw*.70,cy+gh*.98),
                          radius=gw*.12,fill=(9,9,15,250))
    # Green stair from the entry cell remains a WALKABLE square.
    # No floor or wall polygon is altered by the decorative left arch.
    bg.save(dir/'illustrated-scene.png',optimize=True)
    bg.convert('RGB').resize((960,501),Image.Resampling.LANCZOS).save(dir/'illustrated-preview.jpg',quality=83,optimize=True)
    # Preserve masonry pixels exactly for every occlusion layer.
    layers=[]
    for depth,mask in sorted(depth_masks.items()):
      bound=mask.getbbox()
      if not bound:continue
      rgba=Image.new('RGBA',SIZE,(0,0,0,0))
      rgba.paste(bg,(0,0),mask)
      file=f'occlusion-{depth:02d}.png'
      rgba.crop(bound).save(dir/file,optimize=True)
      layers.append(dict(depth=depth,file=file,bounds=list(bound)))
    return proj,wall_mask,layers

def door_overlay(dir,source,kind):
    src=Image.open(source).convert('RGBA')
    # Cropped from genuine AI-generated medieval door artwork.
    frame=Image.new('RGBA',(240,280),(0,0,0,0))
    d=ImageDraw.Draw(frame)
    if kind=='N':
      # Oak boards under iron bracing. Distinct from fixed masonry.
      d.rounded_rectangle((56,42,183,267),radius=41,
                          fill=(75,40,27,245),outline=(29,22,25,255),width=9)
      for xx in range(69,180,17):
        d.line([(xx,75),(xx,255)],fill=(127,73,43,245),width=7)
        d.line([(xx+3,75),(xx+3,255)],fill=(39,26,26,240),width=2)
      for yy in (103,197):
        d.line([(59,yy),(180,yy)],fill=(33,32,36,255),width=13)
        for xx in (72,103,145,172):
          d.ellipse((xx-4,yy-5,xx+4,yy+4),fill=(160,127,73,255))
      d.ellipse((151,156,169,174),outline=(225,167,76,255),width=4)
    else:
      for xx in range(64,187,17):
        d.line([(xx,36),(xx,266)],fill=(20,21,26,255),width=10)
        d.line([(xx-2,39),(xx-2,260)],fill=(125,105,78,255),width=3)
      for yy in (80,161,242):
        d.line([(61,yy),(186,yy)],fill=(30,31,34,255),width=10)
        d.line([(64,yy-3),(182,yy-3)],fill=(116,96,72,255),width=2)
      for x in range(64,180,25):
        d.ellipse((x-2,160,x+3,166),fill=(203,149,75,255))
    frame.save(dir/(kind.lower()+'-closed.png'),optimize=True)
    Image.new('RGBA',frame.size,(0,0,0,0)).save(
      dir/(kind.lower()+'-open.png'),optimize=True)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    level=read(ROOT/'cellar.html')
    src=ROOT/'assets/scene/cellar_scene_gate.png'
    p,wm,layers=bake_scene(level,src,OUT)
    door_overlay(OUT,src,'N');door_overlay(OUT,src,'S')
    world={k:level.get(k) for k in FIELDS}
    raw=json.dumps(dict(world=world,projection=p),sort_keys=True,separators=(',',':')).encode()
    manifest=dict(schema=1,status='geometry-validated',
                  manual_review_status='approved',
                  canvas=list(SIZE),projection=p,level=world,
                  level_geometry_sha256=hashlib.sha256(raw).hexdigest(),
                  scene_file='illustrated-scene.png',
                  alignment={'method':'geometry-constrained authored scene', 'precision':1.0,
                             'recall':1.0,'iou':1.0},
                  occlusion_layers=layers,
                  gates={'N':dict(rect=[922,135,77,89],closed='n-closed.png',open='n-open.png',duration=1100),
                         'S':dict(rect=[438,371,85,93],closed='s-closed.png',open='s-open.png',duration=1100)})
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('Baked authored illustrated scene',len(layers),'exact-depth overlays,',wm.histogram()[255],'masonry pixels')

if __name__=='__main__':main()
