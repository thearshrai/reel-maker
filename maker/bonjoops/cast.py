from lib import *
def face(g,p,cfg,t):
    """shared face. p: turn look lid low brow(height) ba(angle) op cv o mw side blush"""
    c=g.c; tn=p.get('turn',0); nod=p.get('nod',0); sk=cfg['skin']; fx=tn*cfg.get('tr',34); fy=nod*22; ex,ey,rx,ry=cfg['eye']
    bl=p.get('blush',.25)
    for q in(-1,1):
        X=fx*.9+q*cfg['cheek'][0]*(1-.18*max(0,q*tn)); g.src(g.rad(X,fy+cfg['cheek'][1],cfg['cheek'][2],(0,'#ff4f5e',bl*1.25),(.55,'#ff4f5e',bl*.9),(1,'#ff4f5e',0))); g.ell(X,fy+cfg['cheek'][1],cfg['cheek'][2],cfg['cheek'][2]*.8); c.fill()
    bk=0
    if p.get('blink',1): bk=1 if ((t+cfg.get('seed',0))%2.9)<.11 else 0
    es=p.get('es',1)
    for q in(-1,1):
        k=1-.2*max(0,q*tn); X=fx+q*ex*(1-.10*abs(tn)); l=p.get('lid',0)+ (p.get('lidr',0) if q>0 else p.get('lidl',0)); l=max(l,bk)
        eye(g,X,fy+ey,rx*k*es,ry*es,(clamp(p.get('look',(0,0))[0]+tn*.25,-1,1),clamp(p.get('look',(0,0))[1]+nod*.2,-1,1)),min(1,l),p.get('low',0),cfg.get('lidc',sk),cfg.get('iris','#3b2317'),p.get('pr',cfg.get('pr',.46)),cfg.get('lash'))
    if cfg.get('pre_nose'): cfg['pre_nose'](g,p,fx,fy)
    mw=p.get('mw',1); mouth(g,fx*1.05,fy+cfg['mouth'][1],cfg['mouth'][0]*mw,p.get('op',0),p.get('cv',.3),sk,cfg.get('lip'),True,p.get('side',0),p.get('o',0))
    if cfg.get('post_mouth'): cfg['post_mouth'](g,p,fx,fy)
    nx,ny,nr=cfg['nose']; N=lambda:g.ell(fx*1.35+nx,fy+ny,nr*1.08,nr); nc=cfg.get('nosec',mix(sk,'#f0705a',.28)); g.shape(N,nc,dk(nc,.2),(nr*.22,nr*.26),lt(nc,.6),(-nr*.3,-nr*.32),ha=.5)
    bw=cfg['brow']
    for q in(-1,1):
        k=1-.15*max(0,q*tn); h=p.get('brow',0)+(p.get('browr',0) if q>0 else p.get('browl',0)); brow(g,fx+q*(ex+bw[3])*(1-.08*abs(tn)),fy+ey-ry*es-bw[2]-h*26,bw[0]*k,-p.get('ba',0)*.55,bw[1],bw[4],bw[5],q*-1)
def arms(g,p,sh,L,col,skin,side,w=(50,40),cuff=None,hs=1):
    """one arm. hand position is relative to the shoulder"""
    q=side; S=(q*sh[0],sh[1]); k='hr' if q>0 else 'hl'; h=p.get(k,(30,215)); T=(S[0]+q*h[0],S[1]+h[1]); E,T=elbow(S,T,L[0],L[1],q) if not p.get(k+'b') else ik(S,T,L[0],L[1],-q*p[k+'b']); a=g.limb(S,E,T,w[0],w[1],col,dk(col),(8,6)); 
    if cuff: g.c.save(); g.c.translate(*T); g.c.rotate(a); g.rr(-10,-w[1]/2-3,18,w[1]+6,8); g.fill(cuff); g.c.restore()
    ha=a+p.get(k+'a',0)*q; X,Y=T[0]+cos(ha)*14,T[1]+sin(ha)*14; hand(g,X,Y,ha,p.get(k+'p','rel'),skin,hs*1.12,q*-1*p.get(k+'f',1)); return X,Y,ha
def legs(g,p,hip,col,shoe,L=(140,140),w=(66,46),sole='#ffffff',gap=52):
    ph=p.get('walk',None)
    for q in(-1,1):
        if ph is not None: u=ph+(pi if q>0 else 0); fx=sin(u)*88; fy=-max(0,cos(u))*62; F=(fx,-30+fy); fa=-.5*max(0,cos(u))
        else: f=p.get('fr' if q>0 else 'fl',(0,0)); F=(q*gap+f[0],-30+f[1]); fa=p.get('fa',0)*q
        K,F=ik((q*hip[0]*.55,hip[1]),F,L[0],L[1],-1 if ph is not None else q*-.35); g.limb((q*hip[0]*.55,hip[1]),K,F,w[0],w[1],col,dk(col),(9,4))
        c=g.c; c.save(); c.translate(F[0],F[1]+6); c.rotate(fa); d=1 if ph is not None else q; c.scale(d,1)
        P=lambda:g.curve([(-26,-20),(8,-22),(34,-4),(62,2),(66,22),(-24,24),(-32,6)],True,.9); g.shape(P,shoe,dk(shoe,.22),(4,8)); g.rr(-30,16,98,11,5); g.fill(sole); c.restore()
def base(g,x,y,s,p,flip=1,shadow=True):
    c=g.c; c.save(); c.translate(x,y); c.scale(s*flip,s)
    if shadow: g.src(g.rad(0,0,1,(0,'#1d0f33',.42),(.6,'#1d0f33',.26),(1,'#1d0f33',0))); c.save(); c.scale(p.get('shw',170),24); 
    if shadow: c.arc(0,0,1,0,2*pi); g.src(g.rad(0,0,1,(0,'#1d0f33',.42),(.6,'#1d0f33',.26),(1,'#1d0f33',0))); c.fill(); c.restore()
    c.translate(0,p.get('dy',0)); q=p.get('sq',0); c.scale(1+q*.5,1-q)
SK='#f2b98d'
def MAX(g,x,y,s,p,t,flip=1):
    """our learner: mustard jumper, red scarf, big quiff"""
    c=g.c; J='#f6b52c'; N='#2b3a67'; HR='#4a2a1f'; R='#e23d4b'; base(g,x,y,s,p,flip,p.get('ground',1)); br=sin(t*3.2)*3
    if p.get('sit'):
        for q in(-1,1): 
            g.limb((q*46,-96),(q*150,-150),(q*176,-34),76,48,N,dk(N),(9,5)); c.save(); c.translate(q*182,-22); c.scale(q,1); P=lambda:g.curve([(-26,-20),(8,-22),(34,-4),(62,2),(66,22),(-24,24),(-32,6)],True,.9); g.shape(P,'#f7f3ea',dk('#f7f3ea',.2),(4,8)); g.rr(-30,16,98,11,5); g.fill('#e23d4b'); c.restore()
        c.translate(0,196)
    elif p.get('legs',1): legs(g,p,(78,-300),N,'#f7f3ea',sole='#e23d4b')
    c.translate(0,p.get('bob',0)); c.save(); c.translate(0,-300); c.rotate(p.get('lean',0)*.12); c.translate(0,300)
    if p.get('back')=='l': arms(g,p,(80,-540),(128,122),J,SK,-1,cuff=dk(J,.12))
    if p.get('back')=='r': arms(g,p,(80,-540),(128,122),J,SK,1,cuff=dk(J,.12))
    def knit():
        for i in range(3): c.move_to(-160,-470+i*46); c.curve_to(-60,-455+i*46,60,-455+i*46,160,-470+i*46); g.stroke('#fff3d2',13,.9) if i<2 else c.new_path()
    T=lambda:g.curve([(-70,-572-br),(-104,-520-br),(-112,-400),(-98,-292),(0,-280),(98,-292),(112,-400),(104,-520-br),(70,-572-br),(0,-584-br)],True,1); g.shape(T,J,dk(J,.2),(22,8),lt(J,.5),(-9,-4),extra=knit)
    c.save(); T(); c.clip(); c.rectangle(-140,-312,280,40); g.fill(dk(J,.16)); [ (c.move_to(-130+i*18,-312),c.line_to(-130+i*18,-270),g.stroke(dk(J,.3),3,.7)) for i in range(16)]; c.restore()
    # head
    c.save(); c.translate(p.get('hx',0),-600-br+p.get('hy',0)); c.rotate(p.get('tilt',0)*.2); tn=p.get('turn',0)
    g.limb((0,34),(0,6),(0,-24),64,60,dk(SK,.24)); c.translate(0,-128)
    # hair behind, ears
    for q in(-1,1): 
        X=q*118-tn*22; g.shape(lambda:g.ell(X,14,24,30),SK,dk(SK,.2),(4,6)); g.ell(X+q*2,16,11,16); g.fill(dk(SK,.26))
    HD=lambda:g.curve([(0,-128),(78,-112),(116,-40),(112,44),(74,108),(0,130),(-74,108),(-112,44),(-116,-40),(-78,-112)],True,1); g.shape(HD,SK,dk(SK,.17),(20,14),lt(SK,.5),(-8,-6))
    hr=sin(t*5)*2+p.get('hair',0)*8; c.save(); c.translate(tn*12,0)
    HB=lambda:g.curve([(-126-tn*8,20),(-134,-40),(-122,-100),(-88,-146+hr),(-30,-176+hr*2),(40,-186+hr*2.4),(104,-160+hr*2),(132,-112+hr),(118,-88),(132,-50),(126-tn*8,20),(108,-14),(100,-56),(60,-74),(10,-62),(-46,-84),(-92,-62),(-104,-14)],True,.95); g.shape(HB,HR,dk(HR,.3),(16,14),'#8a5138',(-8,-8),ha=.7); 
    for a in((-70,-128,-20,-150),(-6,-132,52,-154),(52,-116,98,-128)): c.move_to(a[0],a[1]+hr); c.curve_to(a[0]+16,a[1]-14+hr,a[2]-14,a[3]-6+hr,a[2],a[3]+hr); g.stroke('#8a5138',7,.8)
    c.restore()
    face(g,p,dict(skin=SK,eye=(46,2,33,40),cheek=(76,56,34),mouth=(44,76),nose=(0,38,25),brow=(33,15,15,4,HR,.2),tr=30,seed=1.1),t)
    if p.get('sweat'): 
        for i in range(3): u=(t*1.3+i*.33)%1; X=(-1 if i%2 else 1)*(104+10*i); Y=-70+u*110; g.c.save(); g.c.translate(X,Y); g.curve([(0,-20),(11,4),(0,15),(-11,4)],True,.9); g.fill('#8fdcff',p['sweat']*(1-u*.6)); g.ell(-3,4,3); g.fill('#ffffff',.8); g.c.restore()
    c.restore()
    # scarf
    SC=lambda:g.curve([(-76,-600-br),(-40,-580-br),(0,-574-br),(40,-580-br),(76,-600-br),(88,-566-br),(50,-540-br),(0,-532-br),(-50,-540-br),(-88,-566-br)],True,.95); sw=sin(t*4)*6
    TL=lambda:g.curve([(-52,-552-br),(-16,-548-br),(-14+sw*.5,-480),(-20+sw,-424),(-66+sw,-430),(-62+sw*.5,-490)],True,.7); g.shape(TL,R,dk(R),(10,4)); g.shape(SC,R,dk(R),(6,12),lt(R,.4),(-6,-6))
    if p.get('back')!='l': HL=arms(g,p,(80,-540),(128,122),J,SK,-1,cuff=dk(J,.12))
    if p.get('back')!='r': arms(g,p,(80,-540),(128,122),J,SK,1,cuff=dk(J,.12))
    c.restore(); c.restore()
def MADAME(g,x,y,s,p,t,flip=1):
    """the mother: bob hair, pearls, burgundy dress"""
    c=g.c; sk='#f6cdaa'; D='#9c2146'; HR='#2a2233'; base(g,x,y,s,p,flip,p.get('ground',1)); br=sin(t*2.8)*3
    if p.get('legs',1): 
        for q in(-1,1): g.limb((q*30,-190),(q*32,-110),(q*34,-34),30,20,sk,dk(sk,.2),(5,3)); P=lambda:g.curve([(q*20,-44),(q*48,-40),(q*78,-8),(q*76,0),(q*42,-4),(q*26,-14),(q*20,0),(q*14,0)],True,.6); g.shape(P,HR,dk(HR),(3,5))
    c.save(); c.translate(0,-300); c.rotate(p.get('lean',0)*.12); c.translate(0,300)
    bk=p.get('back')
    if bk in('l','r'): arms(g,p,(68,-592),(135,135),D,sk,-1 if bk=='l' else 1,(42,30),'#ffffff')
    sw=sin(t*3)*5
    DR=lambda:g.curve([(-58,-628-br),(-88,-580-br),(-78,-480),(-62,-420),(-104,-300),(-146+sw,-170),(-70,-156),(0,-150),(70,-156),(146+sw,-170),(104,-300),(62,-420),(78,-480),(88,-580-br),(58,-628-br),(0,-640-br)],True,.9)
    def fold(): 
        for a,b in((-30,-70),(10,10),(44,82)): c.move_to(a,-400); c.curve_to(a*1.2,-320,b,-260,b+sw,-140); g.stroke(dk(D,.4),7,.6)
    g.shape(DR,D,dk(D,.3),(20,6),lt(D,.35),(-8,-4),extra=fold); g.rr(-66,-436,132,20,9); g.fill('#e8b13a'); g.rr(-14,-440,28,28,7); g.fill('#fbe08a')
    c.save(); c.translate(p.get('hx',0),-650-br+p.get('hy',0)); c.rotate(p.get('tilt',0)*.2); tn=p.get('turn',0)
    # neck + pearls
    NK=lambda:g.curve([(-28,-40),(28,-40),(30,10),(58,34),(0,64),(-58,34),(-30,10)],True,.7); g.shape(NK,dk(sk,.12),dk(sk,.3),(8,-14)); 
    for i in range(9): a=pi*(.12+.76*i/8); g.shape(lambda:g.ell(cos(a)*50,14+sin(a)*26,9.5),'#fbf6ee','#cbbfd0',(3,3))
    c.translate(0,-126)
    HB=lambda:g.curve([(0,-146),(92,-128),(136,-50),(142,60),(150+sw,116),(96,128),(60,90),(-60,90),(-96,128),(-150+sw,116),(-142,60),(-136,-50),(-92,-128)],True,.95); g.shape(HB,HR,dk(HR,.4),(14,10),'#5b4a72',(-8,-6),ha=.7)
    HD=lambda:g.curve([(0,-112),(70,-100),(102,-34),(98,40),(62,102),(0,128),(-62,102),(-98,40),(-102,-34),(-70,-100)],True,1); g.shape(HD,sk,dk(sk,.16),(18,12))
    for q in(-1,1): X=q*112-tn*16; c.move_to(X,48); c.line_to(X+sw*.6,66); g.stroke('#e8b13a',4); g.shape(lambda:g.ell(X+sw*.6,78,12),'#ffd34d','#d9962a',(4,4))
    def fr(): c.translate(tn*10,0); g.curve([(-112,34),(-122,-40),(-92,-128),(0,-152),(92,-128),(122,-40),(112,34),(98,-14),(84,-44),(0,-50),(-84,-44),(-98,-14)],True,.85)
    def frs(): c.save(); fr(); c.restore()
    fcfg=dict(skin=sk,eye=(41,4,29,33),cheek=(66,56,32),mouth=(32,78),nose=(0,40,18),nosec=mix(sk,'#e8806a',.2),brow=(33,9,14,4,HR,.42),tr=27,lash='#1d1526',lip='#d3263f',lidc=mix(sk,'#a45a9a',.42),iris='#3c5a46',seed=1.3)
    face(g,p,fcfg,t); g.shape(frs,HR,dk(HR,.35),(12,10),'#6a5785',(-7,-7),ha=.75); c.move_to(-70+tn*10,-112); c.curve_to(-40,-128,10,-132,46+tn*10,-122); g.stroke('#8d78ab',9,.7)
    # brows above the fringe line so the feeling reads
    fx=tn*27; [brow(g,fx+q*45,4-33*p.get('es',1)-14-(p.get('brow',0))*22,33,-p.get('ba',0)*.55,9,'#120c18',.42,-q) for q in(-1,1)]
    g.ell(tn*27+38,92,4.5); g.fill('#5a2a2a'); c.restore()
    if bk!='l': arms(g,p,(68,-592),(135,135),D,sk,-1,(42,30),'#ffffff')
    if bk!='r': arms(g,p,(68,-592),(135,135),D,sk,1,(42,30),'#ffffff')
    c.restore(); c.restore()
def MAMIE(g,x,y,s,p,t,flip=1):
    """tiny grandma, thick glasses"""
    c=g.c; sk='#f3c6a4'; K='#8d6bc9'; D='#f4efe4'; base(g,x,y,s,p,flip,p.get('ground',1)); br=sin(t*2.4)*2.5
    if p.get('legs',1):
        for q in(-1,1): g.limb((q*36,-120),(q*37,-80),(q*40,-26),34,28,'#d9b48f',dk('#d9b48f'),(5,3)); g.shape(lambda:g.curve([(q*20,-30),(q*56,-30),(q*74,-6),(q*66,2),(q*18,2)],True,.8),'#6b3a4a',dk('#6b3a4a'),(3,5))
    c.save(); c.translate(0,-120); c.rotate(p.get('lean',0)*.12); c.translate(0,120)
    SKT=lambda:g.curve([(-90,-260),(-128,-110),(-60,-94),(60,-94),(128,-110),(90,-260)],True,.8)
    def flo():
        for i in range(24): X=-120+(i*53)%250; Y=-250+(i*37)%160; [ (g.ell(X+cos(a)*6,Y+sin(a)*6,4.6),g.fill('#e8638a')) for a in(0,1.57,3.14,4.71)]; g.ell(X,Y,4); g.fill('#ffd34d')
    g.shape(SKT,D,dk(D,.18),(16,4),extra=flo)
    bk=p.get('back'); 
    if bk in('l','r'): arms(g,p,(84,-355),(85,82),K,sk,-1 if bk=='l' else 1,(44,36),lt(K,.4),.82)
    B=lambda:g.curve([(-60,-392-br),(-98,-350-br),(-116,-250),(-104,-176),(0,-164),(104,-176),(116,-250),(98,-350-br),(60,-392-br),(0,-402-br)],True,1); g.shape(B,K,dk(K,.24),(20,8),lt(K,.4),(-8,-5)); c.move_to(0,-386); c.line_to(0,-170); g.stroke(dk(K,.35),5); [ (g.ell(12,-340+i*48,7.5),g.fill('#ffe9a8')) for i in range(4)]
    CL=lambda:g.curve([(-54,-404-br),(0,-380-br),(54,-404-br),(62,-376-br),(20,-352-br),(0,-366-br),(-20,-352-br),(-62,-376-br)],True,.7); g.shape(CL,'#ffffff','#d9cfe6',(3,7))
    c.save(); c.translate(p.get('hx',0),-398-br+p.get('hy',0)); c.rotate(p.get('tilt',0)*.2); c.translate(0,-100); tn=p.get('turn',0); HW='#f7f4f8'
    curls=[(-108,20,34),(-122,-26,38),(-104,-72,42),(-66,-108,44),(-14,-126,48),(40,-118,46),(86,-88,44),(116,-40,40),(112,12,34)]
    for X,Y,r in curls: g.shape(lambda:g.ell(X-tn*6,Y,r),HW,'#cdc3dd',(7,9))
    g.shape(lambda:g.ell(4,-160,44,38),HW,'#cdc3dd',(8,10)); g.rr(-24,-134,56,12,6); g.fill('#e8638a')
    HD=lambda:g.curve([(0,-104),(72,-92),(106,-28),(108,40),(76,94),(0,112),(-76,94),(-108,40),(-106,-28),(-72,-92)],True,1); g.shape(HD,sk,dk(sk,.15),(18,12))
    for X,Y,r in((-78,-70,30),(-36,-92,32),(12,-98,33),(58,-84,31),(88,-56,26)): g.shape(lambda:g.ell(X+tn*10,Y,r),HW,'#cdc3dd',(6,8))
    def wr(g_,p_,fx,fy):
        for q in(-1,1): c.move_to(fx+q*60,fy+52); c.curve_to(fx+q*70,fy+66,fx+q*68,fy+82,fx+q*58,fy+92); g.stroke(dk(sk,.32),4.5,.8)
    def gl(g_,p_,fx,fy):
        for q in(-1,1): X=fx+q*48*(1-.08*abs(tn)); g.ell(X,fy+4,46*(1-.12*max(0,q*tn)),46); g.src('#ffffff',.14); c.fill_preserve(); g.stroke('#c8872e',9); c.new_path(); c.arc(X,fy+4,36,pi*1.12,pi*1.42); g.stroke('#ffffff',6,.75)
        c.move_to(fx-6,fy+2); c.curve_to(fx-3,fy-6,fx+3,fy-6,fx+6,fy+2); g.stroke('#c8872e',8)
        fog=p.get('fog',0)
        if fog:
            for q in(-1,1): g.ell(fx+q*48,fy+4,42); g.fill('#ffffff',.9*fog)
    face(g,p,dict(skin=sk,eye=(48,4,33,34),cheek=(74,58,28),mouth=(32,72),nose=(0,38,18),brow=(24,8,20,2,'#d8cfe4',.3),tr=26,pre_nose=wr,post_mouth=gl,iris='#4d6fa8',pr=.5,seed=.7),t); c.restore()
    if bk!='l': arms(g,p,(84,-355),(85,82),K,sk,-1,(44,36),lt(K,.4),.82)
    if bk!='r': arms(g,p,(84,-355),(85,82),K,sk,1,(44,36),lt(K,.4),.82)
    c.restore(); c.restore()
def PAPA(g,x,y,s,p,t,flip=1):
    c=g.c; sk='#efad86'; V='#2f5d62'; HR='#8c8796'; base(g,x,y,s,p,flip,p.get('ground',1)); br=sin(t*2.6+1)*3
    if p.get('legs',1): legs(g,p,(100,-280),'#4b3b47','#5a3526',(130,130),(82,58),'#2c1a14',60)
    c.save(); c.translate(0,-280); c.rotate(p.get('lean',0)*.12); c.translate(0,280); WS='#f6f2ea'
    T=lambda:g.curve([(-92,-560-br),(-142,-500-br),(-166,-380),(-140,-276),(0,-262),(140,-276),(166,-380),(142,-500-br),(92,-560-br),(0,-572-br)],True,1)
    def vest(): 
        c.new_path(); c.move_to(-40,-580); c.line_to(0,-440); c.line_to(40,-580); c.close_path(); g.fill(WS); c.move_to(0,-440); c.line_to(0,-260); g.stroke(dk(V,.4),5); [ (g.ell(14,-410+i*46,8),g.fill('#ffd98a')) for i in range(3)]
        for i in range(-4,5):
            c.move_to(-200+i*0,-540+i*70); 
    g.shape(T,V,dk(V,.28),(24,8),lt(V,.35),(-10,-6),extra=vest); g.shape(lambda:g.curve([(-26,-556),(0,-536),(26,-556),(30,-520),(0,-530),(-30,-520)],True,.5),'#c93545',dk('#c93545'),(2,5))
    c.save(); c.translate(p.get('hx',0),-572-br+p.get('hy',0)); c.rotate(p.get('tilt',0)*.2); tn=p.get('turn',0); g.limb((0,24),(0,4),(0,-20),86,82,dk(sk,.24)); c.translate(0,-112)
    for q in(-1,1): X=q*126-tn*20; g.shape(lambda:g.ell(X,8,26,32),sk,dk(sk,.2),(4,6)); g.shape(lambda:g.ell(q*118-tn*8,-22,26,40),HR,dk(HR,.3),(6,8))
    HD=lambda:g.curve([(0,-134),(82,-116),(122,-40),(124,46),(88,108),(0,126),(-88,108),(-124,46),(-122,-40),(-82,-116)],True,1); g.shape(HD,sk,dk(sk,.17),(20,14),lt(sk,.6),(-9,-8)); c.move_to(-46,-104); c.curve_to(-26,-116,4,-120,24,-116); g.stroke('#ffffff',9,.5)
    def mu(g_,p_,fx,fy): 
        w=sin(t*9)*3*p.get('op',0); M=lambda:g.curve([(fx,fy+48),(fx+34,fy+42),(fx+74,fy+62+w),(fx+92,fy+88+w),(fx+58,fy+92+w),(fx+24,fy+84),(fx,fy+74),(fx-24,fy+84),(fx-58,fy+92+w),(fx-92,fy+88+w),(fx-74,fy+62+w),(fx-34,fy+42)],True,.9); g.shape(M,HR,dk(HR,.3),(6,9),lt(HR,.4),(-5,-5))
    face(g,p,dict(skin=sk,eye=(44,-6,28,33),cheek=(84,46,32),mouth=(30,94),nose=(0,32,29),brow=(34,17,12,4,HR,.2),tr=30,post_mouth=mu,seed=2.1),t); c.restore()
    arms(g,p,(112,-520),(128,120),WS,sk,-1,(60,46),'#dcd3e2',1.1); arms(g,p,(112,-520),(128,120),WS,sk,1,(60,46),'#dcd3e2',1.1); c.restore(); c.restore()
def DOG(g,x,y,s,p,t,flip=1):
    """french bulldog, sitting"""
    c=g.c; F='#5b5a6e'; Wt='#f6f0ea'; PK='#e9a3a3'; base(g,x,y,s,p,flip); br=sin(t*3.4)*3
    B=lambda:g.curve([(-60,-250-br),(-96,-160),(-120,-60),(-104,-6),(0,2),(104,-6),(120,-60),(96,-160),(60,-250-br)],True,1); 
    for q in(-1,1): g.shape(lambda:g.ell(q*92,-46,48,52),F,dk(F,.3),(8,8)); g.shape(lambda:g.ell(q*104,-10,46,18),F,dk(F,.3),(4,6))
    g.shape(B,F,dk(F,.28),(18,8),lt(F,.3),(-8,-6)); g.shape(lambda:g.curve([(-40,-240),(-54,-150),(-34,-60),(0,-44),(34,-60),(54,-150),(40,-240)],True,.9),Wt,'#cfc2d2',(12,6))
    for q in(-1,1): g.limb((q*46,-130),(q*48,-70),(q*46,-18),48,42,F,dk(F,.3),(7,4)); g.shape(lambda:g.ell(q*50,-12,34,18),Wt,'#cfc2d2',(4,6)); [ (c.move_to(q*50+i*11,-16),c.line_to(q*50+i*11,-4),g.stroke('#8b7c94',3)) for i in(-1,1)]
    g.shape(lambda:g.curve([(-70,-256),(0,-232),(70,-256),(76,-226),(0,-202),(-76,-226)],True,.9),'#e23d4b',dk('#e23d4b'),(3,8)); g.shape(lambda:g.ell(0,-200,16),'#ffd34d','#d9962a',(4,5))
    c.save(); c.translate(p.get('hx',0),-330-br+p.get('hy',0)); c.rotate(p.get('tilt',0)*.2); tn=p.get('turn',0); fx=tn*24
    er=p.get('ear',0)
    for q in(-1,1): 
        c.save(); c.translate(q*78-tn*10,-78); c.rotate(q*(.18+er*.5)); g.shape(lambda:g.curve([(-36,20),(-30,-60),(0,-104),(30,-60),(36,20)],True,.95),F,dk(F,.3),(7,6)); g.curve([(-18,10),(-14,-46),(0,-78),(14,-46),(18,10)],True,.95); g.fill(PK); c.restore()
    HD=lambda:g.curve([(0,-104),(84,-96),(128,-36),(132,34),(94,88),(0,102),(-94,88),(-132,34),(-128,-36),(-84,-96)],True,1); g.shape(HD,F,dk(F,.28),(18,12),lt(F,.35),(-9,-7)); g.curve([(fx-16,-104),(fx+16,-104),(fx+20,-30),(fx+46,30),(fx-46,30),(fx-20,-30)],True,.8); g.fill(Wt)
    bk=1 if ((t+.4)%3.1)<.11 else 0
    for q in(-1,1): eye(g,fx+q*68,-12,30,31,(clamp(p.get('look',(0,0))[0]),p.get('look',(0,0))[1]) if p.get('look',(0,0))[0]>=0 else p['look'],max(bk,p.get('lid',0)+(p.get('lidr',0) if q>0 else p.get('lidl',0))),p.get('low',0),F,'#5a3416',.62,'#1d1526'); brow(g,fx+q*68,-58-p.get('brow',0)*18-(p.get('browr',0)*22 if q>0 else 0),22,-p.get('ba',0)*.5,9,'#36354a',.25,-q)
    op=p.get('op',0)
    if op>.05: g.shape(lambda:g.curve([(fx-40,46),(fx+40,46),(fx+32,60+60*op),(fx,74+62*op),(fx-32,60+60*op)],True,.9),'#5a1526'); g.ell(fx,62+56*op,22,16+8*op); g.fill('#f0869a')
    for q in(-1,1): g.shape(lambda:g.curve([(fx,20),(fx+q*46,16),(fx+q*78,46),(fx+q*66,82),(fx+q*28,80),(fx,56)],True,.95),Wt,'#cfc2d2',(5,8)); [ (g.ell(fx+q*(34+i*13),48+(i%2)*10,2.8),g.fill('#8b7c94')) for i in range(3)]
    g.shape(lambda:g.curve([(fx-28,10),(fx,2),(fx+28,10),(fx+16,30),(fx,36),(fx-16,30)],True,.9),'#2a2233',None,hi='#7d7390',hoff=(-4,-5)); 
    if p.get('tongue') and op<.05: g.shape(lambda:g.curve([(fx-13,62),(fx+13,62),(fx+14,92),(fx,104),(fx-14,92)],True,.8),'#f0869a','#d8607a',(4,4))
    c.restore(); c.restore()
if __name__=='__main__':
    g=G(1900,1080); g.src('#ffe3b0'); g.c.paint(); t=.95
    MAX(g,230,1020,1,dict(cv=.9,op=.75,brow=.5,hl=(120,-160),hlp='open',hr=(120,-170),hrp='open',turn=.2),t); MADAME(g,660,1020,1,dict(turn=-.4,ba=-.6,op=.5,cv=-.2,hr=(62,150),hrp='fist',hl=(190,-70),hlp='point',look=(-.4,0)),t); MAMIE(g,980,1020,1,dict(cv=.6,look=(.3,0),lidr=.95,hr=(20,120),hl=(40,-20),hlp='open'),t); PAPA(g,1330,1020,1,dict(ba=-.9,cv=-.5,brow=-.2,hr=(20,220),hl=(20,220),lid=.2),t); DOG(g,1700,1020,1,dict(tongue=1,look=(-.5,0),turn=-.3,browr=1),t); g.s.flush(); cv2.imwrite('../test/cast2d.png',g.a[...,:3])
