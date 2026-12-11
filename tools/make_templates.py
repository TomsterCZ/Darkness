"""Exact drawing templates for the isometric cellar (all sizes at 2x; the game draws them at half size).

Geometry (2x):  cell = diamond 136 x 68 px (2:1);  low wall height = 64 px;  hero height ~144 px.
Every standing sprite uses ONE canvas of 136 x 132 px for one cell. Its anchor is the bottom-centre
pixel (68,132) = the cell's front (bottom) corner. Floor tiles are 136 x 68 with the same anchor (68,68).
Run from the repo root:  python3 -I tools/make_templates.py
"""
from PIL import Image, ImageDraw, ImageFont
OUT='assets/templates/'
TW,TH,WH=136,68,64                     # tile width, tile height, wall height
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',10)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',13)
TOP=(214,206,188,255); LEFT=(150,142,128,255); RIGHT=(112,106,96,255); LINE=(255,40,160,255); ANCH=(0,170,255,255)

def dia(cx,top,w=TW,h=TH): return [(cx,top),(cx+w/2,top+h/2),(cx,top+h),(cx-w/2,top+h/2)]
def anchor(d,x,y):
    d.ellipse([x-3,y-3,x+3,y+3],outline=ANCH,width=2); d.line([(x-8,y),(x+8,y)],fill=ANCH); d.line([(x,y-8),(x,y)],fill=ANCH)

def block(h,inset=0.0,canvas=(TW,TH+WH),label=None):
    W_,H_=canvas; im=Image.new('RGBA',canvas,(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=W_/2; base_bottom=H_-1                                   # bottom corner of the cell's floor diamond
    w=TW*(1-2*inset); hh=TH*(1-2*inset); top=base_bottom-TH+TH*inset   # footprint diamond (top y)
    a,b,c,e=dia(cx,top,w,hh)                                    # top,right,bottom,left of footprint
    up=lambda p:(p[0],p[1]-h)
    d.polygon([e,c,up(c),up(e)],fill=LEFT); d.polygon([b,c,up(c),up(b)],fill=RIGHT)
    d.polygon([up(a),up(b),up(c),up(e)],fill=TOP)
    for poly in ([e,c,up(c),up(e)],[b,c,up(c),up(b)],[up(a),up(b),up(c),up(e)]): d.polygon(poly,outline=LINE)
    if inset:                                                   # the full cell footprint for reference
        d.polygon(dia(cx,base_bottom-TH),outline=(255,40,160,110))
    anchor(d,cx,base_bottom)
    return im

# 1. floor tile
fl=Image.new('RGBA',(TW,TH),(0,0,0,0)); d=ImageDraw.Draw(fl)
d.polygon(dia(TW/2,0),fill=TOP,outline=LINE); anchor(d,TW/2,TH-1); fl.save(OUT+'floor_136x68.png')
# 2. seal tile: same as floor, inner diamond marks where the symbol goes
se=fl.copy(); d=ImageDraw.Draw(se); d.polygon(dia(TW/2,TH*.2,TW*.6,TH*.6),outline=(230,170,40,255)); se.save(OUT+'seal_136x68.png')
# 3. wall block, 4. door block (same box; the door goes on one front face)
block(WH).save(OUT+'wall_136x132.png')
dr=block(WH); d=ImageDraw.Draw(dr)
# door frame on the south-west face: middle 50% of the face width, 80% of the height
bx,by=TW/2,TH+WH-1; L=(0,TH/2+WH-1)
p=lambda t,u:(L[0]+(bx-L[0])*t, L[1]+(by-L[1])*t-WH*u)
d.polygon([p(.25,0),p(.75,0),p(.75,.85),p(.25,.85)],outline=(0,200,120,255),width=2); dr.save(OUT+'door_sw_136x132.png')
dr2=block(WH); d=ImageDraw.Draw(dr2); R=(TW,TH/2+WH-1)
p=lambda t,u:(R[0]+(bx-R[0])*t, R[1]+(by-R[1])*t-WH*u)
d.polygon([p(.25,0),p(.75,0),p(.75,.85),p(.25,.85)],outline=(0,200,120,255),width=2); dr2.save(OUT+'door_se_136x132.png')
# 5. crate: footprint inset 12% per side, height 46 px, on the same 136x132 canvas
block(46,inset=.12).save(OUT+'crate_136x132.png')
# 6. hero frame: 136 x 220, feet on the cell centre (68,186); height guide 144 px
hf=Image.new('RGBA',(TW,220),(0,0,0,0)); d=ImageDraw.Draw(hf)
d.polygon(dia(TW/2,220-1-TH),outline=(255,40,160,140)); cx,feet=TW/2,220-1-TH/2
d.rectangle([cx-32,feet-144,cx+32,feet],outline=(0,200,120,200)); d.line([(cx-40,feet-144),(cx+40,feet-144)],fill=(0,200,120,255))
d.line([(cx-40,feet-WH),(cx+40,feet-WH)],fill=(255,140,0,200))      # wall height, for comparison
anchor(d,cx,feet); hf.save(OUT+'hero_frame_136x220.png')

# 7. overview sheet with labels and a small assembled scene showing seams and overlap
sheet=Image.new('RGBA',(1100,800),(22,20,26,255)); d=ImageDraw.Draw(sheet)
d.text((20,14),'Isometric cellar - drawing templates (2x). Pink = edges, blue = anchor (the cell\'s front corner).',font=FB,fill=(235,225,205,255))
items=[('floor_136x68.png','floor tile 136x68'),('seal_136x68.png','seal tile 136x68'),('wall_136x132.png','wall block 136x132'),
       ('door_sw_136x132.png','door, SW face'),('door_se_136x132.png','door, SE face'),('crate_136x132.png','crate (inset 12%, h 46)'),('hero_frame_136x220.png','hero frame 136x220')]
x=20
for f,lab in items:
    im=Image.open(OUT+f); y=270-im.size[1]
    sheet.alpha_composite(im,(x,y)); d.text((x,280),lab,font=F,fill=(235,225,205,255)); d.text((x,294),f'{im.size[0]}x{im.size[1]}',font=F,fill=(160,150,135,255)); x+=152
# assembled mini scene: P(c,r) = origin + ((c-r)*68, (c+r)*34)
ox,oy=540,420
def place(im,c,r,kind):
    bxp=ox+(c-r)*TW/2; byp=oy+(c+r+1)*TH/2+TH/2            # bottom corner of cell (c,r)
    sheet.alpha_composite(im,(int(bxp-im.size[0]/2),int(byp-im.size[1]+1)))
floor=Image.open(OUT+'floor_136x68.png'); wall=Image.open(OUT+'wall_136x132.png'); crate=Image.open(OUT+'crate_136x132.png'); hero=Image.open(OUT+'hero_frame_136x220.png')
cells=[(c,r) for c in range(5) for r in range(4)]
for c,r in cells: place(floor,c,r,'f')
standing=[(c,0,'w') for c in range(5)]+[(0,r,'w') for r in range(1,4)]+[(2,2,'c'),(3,1,'h'),(4,3,'w'),(3,3,'w')]
for c,r,k in sorted(standing,key=lambda t:(t[0]+t[1],{'w':0,'c':1,'h':2}[t[2]])):
    place({'w':wall,'c':crate,'h':hero}[k],c,r,k)
d.text((20,330),'Assembled: draw floor first, then every standing sprite sorted by (column + row) - front ones last.',font=F,fill=(235,225,205,255))
d.text((20,346),'Adjacent wall blocks must meet without a visible seam; nothing may stick out past its own 136px width.',font=F,fill=(235,225,205,255))
sheet.save(OUT+'templates_sheet.png')
print('ok')
