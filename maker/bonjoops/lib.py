"""Flat cartoon drawing kit (cairo). Everything is a vector, so it is sharp at any size."""
import cairocffi as C,numpy as np,math,cv2,os
W,H=1080,1920; pi=math.pi; sin,cos=math.sin,math.cos
def hx(c): 
    if isinstance(c,tuple): return c
    c=c.lstrip('#'); return tuple(int(c[i:i+2],16)/255 for i in(0,2,4))
def mix(a,b,k): a,b=hx(a),hx(b); return tuple(x+(y-x)*k for x,y in zip(a,b))
dk=lambda c,k=.24: mix(c,(.20,.07,.33),k)
lt=lambda c,k=.3: mix(c,(1,.97,.86),k)
lerp=lambda a,b,k:a+(b-a)*k
clamp=lambda v,a=0,b=1:max(a,min(b,v))
def smooth(k): k=clamp(k); return k*k*(3-2*k)
def out(k): return 1-(1-clamp(k))**3
def back(k,o=1.7): k=clamp(k)-1; return 1+(o+1)*k**3+o*k*k
def spring(t,f=2.6,d=5): return 1-math.exp(-d*t)*cos(2*pi*f*t) if t>0 else 0
class G:
    def __init__(s,w=W,h=H,arr=None):
        s.a=np.zeros((h,w,4),np.uint8) if arr is None else arr; s.s=C.ImageSurface.create_for_data(memoryview(s.a).cast('B'),C.FORMAT_ARGB32,w,h,w*4); s.c=C.Context(s.s); s.c.set_line_cap(C.LINE_CAP_ROUND); s.c.set_line_join(C.LINE_JOIN_ROUND); s.w,s.h=w,h
    def src(s,c,a=1):
        if isinstance(c,(C.LinearGradient,C.RadialGradient)): s.c.set_source(c)
        else: s.c.set_source_rgba(*hx(c),a)
    def lin(s,x0,y0,x1,y1,*st):
        g=C.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(p,*hx(c),a) for p,c,a in st]; return g
    def rad(s,x,y,r,*st,r0=0):
        g=C.RadialGradient(x,y,r0,x,y,r); [g.add_color_stop_rgba(p,*hx(c),a) for p,c,a in st]; return g
    # paths -------------------------------------------------
    def curve(s,P,closed=True,k=.5):
        c=s.c; n=len(P); c.move_to(*P[0]); rng=range(n if closed else n-1)
        for i in rng:
            p0=P[(i-1)%n] if closed or i>0 else P[0]; p1=P[i]; p2=P[(i+1)%n]; p3=P[(i+2)%n] if closed or i+2<n else P[-1]; q=.105+.075*k
            c.curve_to(p1[0]+(p2[0]-p0[0])*q,p1[1]+(p2[1]-p0[1])*q,p2[0]-(p3[0]-p1[0])*q,p2[1]-(p3[1]-p1[1])*q,*p2)
        if closed: c.close_path()
    def poly(s,P): s.c.move_to(*P[0]); [s.c.line_to(*p) for p in P[1:]]; s.c.close_path()
    def ell(s,x,y,rx,ry=None,rot=0):
        ry=rx if ry is None else ry; c=s.c; c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(rx,.01),max(ry,.01)); c.new_sub_path(); c.arc(0,0,1,0,2*pi); c.close_path(); c.restore()
    def rr(s,x,y,w,h,r):
        c=s.c; r=min(r,w/2,h/2); c.new_sub_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
    # fills -------------------------------------------------
    def fill(s,c,a=1): s.src(c,a); s.c.fill()
    def stroke(s,c,w,a=1): s.src(c,a); s.c.set_line_width(w); s.c.stroke()
    def shape(s,path,base,shade=None,off=(16,12),hi=None,hoff=(-12,-10),sa=1,ha=.55,extra=None):
        """flat shape + one soft-edged shadow side + one light side, clipped inside"""
        c=s.c; c.save(); path(); c.clip(); s.src(base); c.paint()
        if extra: extra()
        big=lambda: c.rectangle(-4000,-4000,8000,8000)
        c.set_fill_rule(C.FILL_RULE_EVEN_ODD)
        if shade is not None: c.save(); c.translate(-off[0],-off[1]); path(); c.restore(); big(); s.fill(shade,sa)
        if hi is not None: c.save(); c.translate(-hoff[0],-hoff[1]); path(); c.restore(); big(); s.fill(hi,ha)
        c.set_fill_rule(C.FILL_RULE_WINDING); c.restore()
    def limb(s,p0,p1,p2,w0,w1,base,shade=None,off=(9,6),hi=None,n=18,extra=None):
        """soft tube from p0 through p1 to p2"""
        cx,cy=2*p1[0]-(p0[0]+p2[0])/2,2*p1[1]-(p0[1]+p2[1])/2; L=[];R=[]
        for i in range(n+1):
            t=i/n; x=(1-t)**2*p0[0]+2*t*(1-t)*cx+t*t*p2[0]; y=(1-t)**2*p0[1]+2*t*(1-t)*cy+t*t*p2[1]
            dx=2*(1-t)*(cx-p0[0])+2*t*(p2[0]-cx); dy=2*(1-t)*(cy-p0[1])+2*t*(p2[1]-cy); q=math.hypot(dx,dy)+1e-6; w=(w0+(w1-w0)*t)/2; L.append((x-dy/q*w,y+dx/q*w)); R.append((x+dy/q*w,y-dx/q*w))
            if i==n: ang=math.atan2(dy,dx)
            if i==0: a0=math.atan2(dy,dx)
        def path():
            c=s.c; c.new_path(); c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; c.arc_negative(p2[0],p2[1],w1/2,ang+pi/2,ang-pi/2); [c.line_to(*p) for p in R[::-1]]; c.arc_negative(p0[0],p0[1],w0/2,a0-pi/2,a0-3*pi/2); c.close_path()
        s.shape(path,base,shade,off,hi,(-6,-5),extra=extra); return ang
def ik(S,T,a,b,bend=1):
    dx,dy=T[0]-S[0],T[1]-S[1]; d=math.hypot(dx,dy)+1e-6; m=(a+b)*.999
    if d>m: T=(S[0]+dx/d*m,S[1]+dy/d*m); d=m; dx,dy=T[0]-S[0],T[1]-S[1]
    if d<abs(a-b)+1: d=abs(a-b)+1
    k=(a*a-b*b+d*d)/(2*d); h=math.sqrt(max(0,a*a-k*k)); ux,uy=dx/d,dy/d; return (S[0]+ux*k-uy*h*bend,S[1]+uy*k+ux*h*bend),T
def elbow(S,T,a,b,q):
    """natural elbow: out when the hand is low, down when the hand is up"""
    c=[ik(S,T,a,b,m) for m in(1,-1)]; up=clamp((S[1]+70-T[1])/140); return max(c,key=lambda e:q*(e[0][0]-S[0])*(1-.75*up)+(e[0][1]-S[1])*(.15+up))
def hand(g,x,y,ang,pose,skin,s=1,flip=1):
    """ang: where the fingers point"""
    c=g.c; sh=dk(skin,.2); c.save(); c.translate(x,y); c.rotate(ang); c.scale(s,s*flip)
    def fing(a,l,w=17,x0=10,y0=0): 
        c.move_to(x0+cos(a)*8,y0+sin(a)*14); c.line_to(x0+cos(a)*l,y0+sin(a)*l)
    if pose=='open':
        for col_,dw,ox in((sh,0,(2.5,2.5)),(skin,-1,(0,0))):
            c.save(); c.translate(*ox)
            for a,l in((-.62,50),(-.2,58),(.2,56),(.6,48)): fing(a,l); g.stroke(col_,17+dw)
            c.move_to(2,16); c.line_to(6,44); g.stroke(col_,18+dw); g.ell(8,0,25,26); g.fill(col_); c.restore()
    elif pose=='point': # index out, thumb up: reads as 'you!'
        c.move_to(8,-17); c.line_to(70,-20); g.stroke(sh,22); c.move_to(8,-18); c.line_to(69,-21); g.stroke(skin,19)
        g.shape(lambda:g.rr(-18,-26,48,56,20),skin,sh,(3,6))
        for i in range(3): c.move_to(16,-1+i*11); c.line_to(29,-1+i*11); g.stroke(sh,3)
        c.move_to(-6,-14); c.line_to(6,-48); g.stroke(sh,19); c.move_to(-7,-15); c.line_to(5,-48); g.stroke(skin,16)
    elif pose=='thumb':
        c.rotate(-ang*(1 if flip>0 else -1)); c.scale(1 if cos(ang)>0 else -1,1 if flip>0 else -1); g.shape(lambda:g.rr(-18,-26,54,54,22),skin,sh,(4,7)); [ (c.move_to(18,-12+i*13),c.line_to(34,-12+i*13),g.stroke(sh,3)) for i in range(3)]; c.move_to(4,-16); c.line_to(12,-58); g.stroke(sh,22); c.move_to(3,-17); c.line_to(11,-58); g.stroke(skin,19)
    elif pose=='fist':
        g.shape(lambda:g.rr(-18,-26,52,52,22),skin,sh,(4,7)); 
        for i in range(3): c.move_to(20,-13+i*13); c.line_to(33,-13+i*13); g.stroke(sh,3)
        c.move_to(6,-14); c.line_to(16,10); g.stroke(sh,17); c.move_to(5,-15); c.line_to(15,8); g.stroke(skin,14)
    else: # relaxed
        for col_,o in((sh,3),(skin,0)):
            c.save(); c.translate(o,o)
            c.move_to(4,-10); c.line_to(42,-9); g.stroke(col_,17); c.move_to(4,2); c.line_to(47,4); g.stroke(col_,17); c.move_to(4,13); c.line_to(40,17); g.stroke(col_,16); c.move_to(2,-14); c.line_to(22,-30); g.stroke(col_,15); g.ell(6,0,24,24); g.fill(col_); c.restore()
    c.restore()
def eye(g,x,y,rx,ry,look=(0,0),lid=0,low=0,skin='#f0b88f',iris='#3b2317',pr=.46,lash=None,tilt=0,shape_=0,hl=True):
    """lid 0 open .. 1 closed, low = bottom lid (smile)"""
    c=g.c; c.save(); c.translate(x,y); c.rotate(tilt)
    if lid>=.93:
        c.move_to(-rx,ry*.15); c.curve_to(-rx*.5,ry*.5,rx*.5,ry*.5,rx,ry*.15); g.stroke(lash or dk(skin,.75),max(5,rx*.2)); c.restore(); return
    g.ell(0,0,rx+2.5,ry+3); g.fill(dk(skin,.28)); 
    c.save(); g.ell(0,0,rx,ry); c.clip(); g.src('#fffdf8'); c.paint(); g.ell(0,-ry*1.25,rx*1.5,ry*.95); g.fill('#d9d0e6',.6)
    r=min(rx,ry)*pr; px,py=look[0]*(rx-r*.75),look[1]*(ry-r*.8); g.ell(px,py,r*1.14,r*1.2); g.fill(iris); g.ell(px,py,r*.72,r*.76); g.fill('#120a10')
    if hl: g.ell(px-r*.36,py-r*.42,r*.34); g.fill('#ffffff'); g.ell(px+r*.42,py+r*.4,r*.16); g.fill('#ffffff',.8)
    if lid>0: yl=-ry+2*ry*lid*.98; c.rectangle(-rx*2,-ry*2,rx*4,ry+yl); g.fill(skin); c.rectangle(-rx*2,yl-2,rx*4,7); g.fill(dk(skin,.3))
    if low>0: yb=ry-2*ry*low*.5; g.ell(0,yb+ry*1.5,rx*2.1,ry*1.5); g.fill(skin)
    c.restore()
    if lash:
        yl=-ry+2*ry*lid*.98 if lid>0 else -ry; k=math.sqrt(max(0,1-(yl/ry)**2)) if lid>.02 else 0
        if lid>.02: c.move_to(-rx*k,yl); c.line_to(rx*k,yl); g.stroke(lash,6.5)
        else: 
            c.save(); c.scale(rx+1,ry+1); c.new_path(); c.arc(0,0,1,pi*1.1,pi*1.9); c.restore(); g.stroke(lash,6.5)
    c.restore()
def mouth(g,x,y,w,op,cv=.3,skin='#f0b88f',lip=None,teeth=True,side=0,o=0):
    """w half width, op 0..1 open, cv smile(+)/sad(-), o 0..1 = round 'o' """
    c=g.c; c.save(); c.translate(x,y); c.rotate(side*.16); w=w*(1-.5*o); line=lip or dk(skin,.72)
    if op<.07:
        c.move_to(-w,-cv*w*.45); c.curve_to(-w*.45,cv*w*.62,w*.45,cv*w*.62,w,-cv*w*.45); g.stroke(line,8 if not lip else 13)
        if not lip:
            for q in(-1,1): c.move_to(q*w-2*q,-cv*w*.45-4); c.line_to(q*w+3*q,-cv*w*.45+6*(1 if cv<0 else -1)); g.stroke(line,6)
        c.restore(); return
    h=w*(.25+1.35*op); t=-cv*w*.42; up=h*(.22+.35*o)-min(0,cv)*w*.35
    def p(): c.new_path(); c.move_to(-w,t); c.curve_to(-w*.6,-up,w*.6,-up,w,t); c.curve_to(w*(1.0+.12*o),t+h*.9,w*.5,h*.92,0,h*.92); c.curve_to(-w*.5,h*.92,-w*(1.0+.12*o),t+h*.9,-w,t); c.close_path()
    if lip: p(); g.stroke(lip,17)
    else: p(); g.stroke(dk(skin,.5),7)
    c.save(); p(); c.clip(); g.src('#5a1526'); c.paint(); g.ell(0,h*1.02,w*.72,h*.5); g.fill('#e2607a'); g.ell(0,h*.98,w*.5,h*.3); g.fill('#f0869a',.7)
    if teeth: c.new_path(); c.move_to(-w*1.1,t-up); c.line_to(w*1.1,t-up); c.line_to(w*.95,t*.5+h*.05); c.curve_to(w*.5,h*.2-up*.45,-w*.5,h*.2-up*.45,-w*.95,t*.5+h*.05); c.close_path(); g.fill('#fffaf2')
    c.restore(); c.restore()
def brow(g,x,y,l,ang,w,col,arch=.25,flip=1):
    c=g.c; c.save(); c.translate(x,y); c.scale(flip,1); c.rotate(ang); 
    c.new_path(); c.move_to(-l,w*.28); c.curve_to(-l*.4,-l*arch-w*.55,l*.4,-l*arch-w*.55,l,w*.1); c.curve_to(l*.4,-l*arch+w*.45,-l*.4,-l*arch+w*.75,-l,w*.28); c.close_path(); g.src(col); c.fill_preserve(); g.stroke(col,w*.35); c.restore()
# pose = dict of numbers + a few names. keys: [(time, pose, seconds to get there, ease)]
def anim(keys,t):
    P=dict(keys[0][1])
    for tk,p,d,*e in keys[1:]:
        if t<tk: break
        k=(e[0] if e else out)((t-tk)/max(d,1e-3)) if t<tk+d*1.0001 or (e and e[0] is spring) else 1
        for n,v in p.items():
            a=P.get(n,0 if not isinstance(v,(str,tuple)) else v)
            if isinstance(v,str) or isinstance(a,str): P[n]=v if k>.3 else a
            elif isinstance(v,tuple): P[n]=tuple(lerp(q,r,k) for q,r in zip(a,v))
            else: P[n]=lerp(a,v,k)
    return P
