import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(5,11,23); GOLD=(217,184,117); SILVER=(196,205,217); BLUE=(70,137,222); WHITE=(236,240,246)
hexc=lambda c:'#%02x%02x%02x'%c
OUT=os.environ.get('OUT','/home/claude/logo/out'); os.makedirs(OUT,exist_ok=True)
FI='/usr/share/fonts/opentype/inter/'
def font(w,s): return ImageFont.truetype(FI+f'Inter-{w}.otf',s)

# ---- shapes in 512 space ----
def ell(cx,cy,rx,ry,rot,n=240,a0=0,a1=360):
    r=math.radians(rot); pts=[]
    for i in range(n+1):
        t=math.radians(a0+(a1-a0)*i/n); x=rx*math.cos(t); y=ry*math.sin(t)
        pts.append((cx+x*math.cos(r)-y*math.sin(r), cy+x*math.sin(r)+y*math.cos(r)))
    return pts

def opt1():  # Órbita: A sólida plata->azul + órbita dorada
    A=[(256,78),(404,410),(340,410),(256,214),(172,410),(108,410)]
    return dict(name='orbita',polys=[('grad',A)],
      ring=(256,292,190,62,-18,20),
      dots=[('gold',ell(256,292,190,62,-18,n=1,a0=152,a1=152)[0],17)])
def opt2():  # Matraz: matraz Erlenmeyer que forma una A, líquido dorado
    body=[(220,92),(292,92),(292,200),(402,410),(110,410),(220,200)]
    liquid=[(166,300),(346,300),(402,410),(110,410)]
    return dict(name='matraz',polys=[('gold',liquid)],outline=[('silver',body+[body[0]],22)],
      strokes=[('silver',[(204,92),(308,92)],22),('navy',[(150,300),(362,300)],0)],
      dots=[('navy',(222,360),13),('navy',(270,334),9),('navy',(300,374),11)],front_back=False)
def opt3():  # Nodos: A hecha de líneas y nodos (red / IA)
    P={'top':(256,86),'l':(116,412),'r':(396,412),'cl':(176,272),'cr':(336,272)}
    lines=[(P['top'],P['l']),(P['top'],P['r']),(P['cl'],P['cr'])]
    return dict(name='nodos',polys=[],lines=[('silver',l,20) for l in lines],
      dots=[('gold',P['top'],34),('blue',P['l'],26),('blue',P['r'],26),('gold',P['cl'],24),('gold',P['cr'],24)],front_back=False)
OPTS=[opt1(),opt2(),opt3()]

def col(k,bg):
    return {'gold':GOLD,'silver':SILVER if bg==NAVY else (88,100,122),'blue':BLUE,'navy':bg,'grad':None}[k]

def draw_icon(img,ox,oy,size,o,bg):
    S=size/512; d=ImageDraw.Draw(img)
    tr=lambda p:(ox+p[0]*S,oy+p[1]*S)
    def poly(kind,pts):
        if kind=='grad':
            W,H=img.size; m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([tr(p) for p in pts],fill=255)
            g=Image.new('RGB',(W,H)); gd=ImageDraw.Draw(g)
            top=(236,241,248) if bg==NAVY else (150,162,182); bot=BLUE
            for y in range(int(oy),int(oy+size)+1):
                t=min(1,max(0,(y-oy-78*S)/(332*S))); gd.line([(ox,y),(ox+size,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3)))
            img.paste(g,(0,0),m)
        else: d.polygon([tr(p) for p in pts],fill=col(kind,bg))
    def stroke(kind,pts,w):
        if w==0: w=10
        pts=[tr(p) for p in pts]; d.line(pts,fill=col(kind,bg),width=max(1,int(w*S)),joint='curve')
        for p in (pts[0],pts[-1]): r=w*S/2; d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col(kind,bg))
    def ring_half(front):
        cx,cy,rx,ry,rot,w=o['ring']; W,H=img.size
        m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m)
        md.polygon([tr(p) for p in ell(cx,cy,rx+w/2,ry+w/2,rot)],fill=255)
        md.polygon([tr(p) for p in ell(cx,cy,rx-w/2,ry-w/2,rot)],fill=0)
        r=math.radians(rot); loc=lambda x,y:(cx+x*math.cos(r)-y*math.sin(r),cy+x*math.sin(r)+y*math.cos(r))
        half=[loc(-400,0),loc(400,0),loc(400,-300 if not front else 300),loc(-400,-300 if not front else 300)]
        h=Image.new('L',(W,H),0); ImageDraw.Draw(h).polygon([tr(p) for p in half],fill=255)
        from PIL import ImageChops
        img.paste(GOLD,(0,0),ImageChops.multiply(m,h))
    if 'ring' in o: ring_half(False)
    for k,pts in o.get('polys',[]): poly(k,pts)
    if 'ring' in o: ring_half(True)
    for k,pts,w in o.get('outline',[]):
        pts2=[tr(p) for p in pts]; d.line(pts2,fill=col(k,bg),width=int(w*S),joint='curve')
        for p in pts2: r=w*S/2; d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col(k,bg))
    for k,l,w in o.get('lines',[]): stroke(k,list(l),w)
    for k,pts,w in o.get('strokes',[]): stroke(k,pts,w)
    for k,p,r in o.get('dots',[]):
        p=tr(p); r*=S; d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col(k,bg))

def spaced(d,xy,text,f,fill,track):
    x,y=xy
    for ch in text:
        d.text((x,y),ch,font=f,fill=fill); x+=d.textlength(ch,font=f)+track
    return x
def text_w(d,text,f,track): return sum(d.textlength(c,font=f) for c in text)+track*(len(text)-1)

def lockup(img,ox,oy,h,o,bg):
    draw_icon(img,ox,oy,h,o,bg); d=ImageDraw.Draw(img)
    f1=font('SemiBold',int(h*0.30)); f2=font('Medium',int(h*0.115))
    fg=WHITE if bg==NAVY else NAVY
    x=ox+h*1.02
    spaced(d,(x,oy+h*0.22),'ALQUIMIA',f1,fg,h*0.035)
    spaced(d,(x+h*0.01,oy+h*0.60),'TECHNOLOGIES MX',f2,GOLD if bg==NAVY else (160,128,60),h*0.045)

SS=3
def sheet():
    W,H=1800*SS,1220*SS; img=Image.new('RGB',(W,H),(14,20,32)); d=ImageDraw.Draw(img)
    names=['1 · Órbita','2 · Matraz','3 · Nodos']
    sub=['La A actual, más limpia y geométrica','Un matraz que forma la A: alquimia + tecnología','Una A hecha de nodos: IA y conexiones']
    cw=600*SS
    for i,o in enumerate(OPTS):
        x0=i*cw
        d.rectangle((x0+20*SS,20*SS,x0+cw-20*SS,560*SS),fill=NAVY)
        draw_icon(img,x0+150*SS,60*SS,300*SS,o,NAVY)
        lockup(img,x0+60*SS,400*SS,120*SS,o,NAVY)
        d.rectangle((x0+20*SS,580*SS,x0+cw-20*SS,900*SS),fill=(250,250,248))
        lockup(img,x0+60*SS,640*SS,120*SS,o,(250,250,248))
        # tamaños chicos
        for j,s in enumerate([64,32,16]):
            bx=x0+70*SS+j*110*SS; by=800*SS
            d.rounded_rectangle((bx,by,bx+s*SS+16*SS,by+s*SS+16*SS) if False else (bx,by-10*SS,bx+80*SS,by+70*SS),radius=12*SS,fill=NAVY)
            draw_icon(img,bx+40*SS-s*SS/2,by+30*SS-s*SS/2,s*SS,o,NAVY)
        d.text((x0+40*SS,930*SS),names[i],font=font('SemiBold',44*SS),fill=WHITE)
        d.text((x0+40*SS,995*SS),sub[i],font=font('Regular',24*SS),fill=SILVER)
    d.text((40*SS,1110*SS),'Propuestas de logo · Alquimia Technologies MX · colores aprobados: azul noche, dorado, plata y azul digital',font=font('Regular',24*SS),fill=(140,150,168))
    img.resize((W//SS,H//SS),Image.LANCZOS).save(f'{OUT}/logo-opciones.png',optimize=True)

def icon_png(o,px,path):
    img=Image.new('RGB',(px*SS,px*SS),NAVY); draw_icon(img,0,0,px*SS,o,NAVY)
    img.resize((px,px),Image.LANCZOS).save(path,optimize=True)

# ---- SVG output (same geometry) ----
def svg_icon(o,bg=NAVY,with_bg=True):
    c=lambda k:hexc(col(k,bg)); s=[]
    s.append('<defs><linearGradient id="g" x1="0" y1="78" x2="0" y2="410" gradientUnits="userSpaceOnUse"><stop stop-color="#ecf1f8"/><stop offset="1" stop-color="#4689de"/></linearGradient></defs>')
    if with_bg: s.append(f'<rect width="512" height="512" rx="96" fill="{hexc(bg)}"/>')
    P=lambda pts:' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
    if 'ring' in o:
        cx,cy,rx,ry,rot,w=o['ring']; uid=o['name']+hexc(bg)[1:]
        s.append(f'<clipPath id="b{uid}"><rect x="{cx-400}" y="{cy-300}" width="800" height="300" transform="rotate({rot} {cx} {cy})"/></clipPath><clipPath id="f{uid}"><rect x="{cx-400}" y="{cy}" width="800" height="300" transform="rotate({rot} {cx} {cy})"/></clipPath>')
        ringel=lambda cp:f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({rot} {cx} {cy})" fill="none" stroke="#d9b875" stroke-width="{w}" clip-path="url(#{cp}{uid})"/>'
        s.append(ringel('b'))
    for k,pts in o.get('polys',[]): s.append(f'<polygon points="{P(pts)}" fill="{"url(#g)" if k=="grad" else c(k)}"/>')
    if 'ring' in o: s.append(ringel('f'))
    for k,pts,w in o.get('outline',[]): s.append(f'<polyline points="{P(pts)}" fill="none" stroke="{c(k)}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    for k,l,w in o.get('lines',[]): s.append(f'<line x1="{l[0][0]}" y1="{l[0][1]}" x2="{l[1][0]}" y2="{l[1][1]}" stroke="{c(k)}" stroke-width="{w}" stroke-linecap="round"/>')
    for k,pts,w in o.get('strokes',[]): s.append(f'<polyline points="{P(pts)}" fill="none" stroke="{c(k)}" stroke-width="{w or 10}" stroke-linecap="round" stroke-linejoin="round"/>')
    for k,p,r in o.get('dots',[]): s.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{c(k)}"/>')
    return s
def write_svgs(o,d):
    open(f'{d}/{o["name"]}-icono.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'+''.join(svg_icon(o))+'</svg>\n')
    inner=''.join(svg_icon(o,with_bg=False))
    for bg,fn in ((NAVY,'oscuro'),((250,250,248),'claro')):
        inner=''.join(svg_icon(o,bg=bg,with_bg=False)); fg=hexc(WHITE if bg==NAVY else NAVY); gold='#d9b875' if bg==NAVY else '#a0803c'
        open(f'{d}/{o["name"]}-horizontal-{fn}.svg','w').write(
         f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 512"><rect width="1560" height="512" fill="{hexc(bg)}"/>'+inner+
         f'<text x="530" y="270" font-family="Inter, Montserrat, Arial, sans-serif" font-weight="600" font-size="154" letter-spacing="18" fill="{fg}">ALQUIMIA</text>'
         f'<text x="536" y="372" font-family="Inter, Montserrat, Arial, sans-serif" font-weight="500" font-size="59" letter-spacing="23" fill="{gold}">TECHNOLOGIES MX</text></svg>\n')

if __name__=='__main__':
    sheet()
    for o in OPTS:
        write_svgs(o,OUT); icon_png(o,512,f'{OUT}/{o["name"]}-icono-512.png')
    print(os.listdir(OUT))
