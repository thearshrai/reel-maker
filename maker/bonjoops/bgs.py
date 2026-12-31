from lib import *
import random
def cv(w=1512,h=2688): g=G(w,h); g.c.scale(1.4,1.4); return g   # drawn 1.4x bigger than the frame for zooms
def img(g): g.s.flush(); return g.a.copy()
def frame_pic(g,x,y,w,h,kind):
    g.shape(lambda:g.rr(x,y,w,h,8),'#c8872e',dk('#c8872e'),(8,8),lt('#c8872e',.5),(-5,-5)); a,b,cw,ch=x+16,y+16,w-32,h-32; c=g.c; c.save(); c.rectangle(a,b,cw,ch); c.clip(); g.src('#f7ecd4'); c.paint()
    if kind=='eiffel':
        g.src(g.lin(0,b,0,b+ch,(0,'#ffb98a',1),(1,'#ffe3b8',1))); c.paint(); m=a+cw/2; g.poly([(m-3,b+ch*.12),(m+3,b+ch*.12),(m+10,b+ch*.5),(m+34,b+ch*.92),(m+16,b+ch*.92),(m,b+ch*.7),(m-16,b+ch*.92),(m-34,b+ch*.92),(m-10,b+ch*.5)]); g.fill('#7a3f58'); g.rr(m-18,b+ch*.48,36,6,2); g.fill('#7a3f58'); g.ell(a+cw*.5,b+ch*1.05,cw*.8,ch*.16); g.fill('#6f9d6a')
    elif kind=='cheese': g.src('#a9c9c4'); c.paint(); g.poly([(a+cw*.12,b+ch*.7),(a+cw*.8,b+ch*.35),(a+cw*.9,b+ch*.7)]); g.fill('#ffcf4d'); [ (g.ell(a+cw*q,b+ch*r,ch*.05),g.fill('#e0a52c')) for q,r in((.45,.62),(.62,.55),(.75,.63))]
    else: g.src('#d8a6a6'); c.paint(); g.ell(a+cw/2,b+ch*.42,cw*.2,ch*.2); g.fill('#f3c6a4'); g.ell(a+cw/2,b+ch*1.0,cw*.36,ch*.4); g.fill('#5b3b6b'); g.ell(a+cw/2,b+ch*.28,cw*.23,ch*.12); g.fill('#e9e4ee')
    c.restore()
def lamp(g,x,y,r=120):
    c=g.c; c.move_to(x,0); c.line_to(x,y-60); g.stroke('#5d3a2e',6); g.shape(lambda:g.curve([(x-r*.35,y-70),(x+r*.35,y-70),(x+r,y+20),(x,y+34),(x-r,y+20)],True,.6),'#e2574c',dk('#e2574c'),(16,6),lt('#e2574c',.5),(-10,-6)); g.ell(x,y+24,r*.8,12); g.fill('#ffe9a8')
def glow(g,x,y,r,a=.5,col='#ffdf8c'): g.src(g.rad(x,y,r,(0,col,a),(.4,col,a*.45),(1,col,0))); g.c.paint()
def dining():
    g=cv(); c=g.c; g.src(g.lin(0,0,0,1330,(0,'#2f6f70',1),(1,'#3d8a83',1))); c.paint(); random.seed(3)
    for r in range(17):
        for k in range(11):
            x=k*108+(54 if r%2 else 0); y=r*82+20; c.save(); c.translate(x,y); g.ell(0,-9,5,12); g.fill('#5aa79b',.6); g.ell(-9,4,5,10,.9); g.fill('#5aa79b',.6); g.ell(9,4,5,10,-.9); g.fill('#5aa79b',.6); c.restore()
    # window with evening village
    g.shape(lambda:g.rr(610,330,360,520,10),'#f4e8d2',dk('#f4e8d2',.2),(10,10)); c.save(); c.rectangle(634,354,312,472); c.clip(); g.src(g.lin(0,354,0,826,(0,'#3b3f86',1),(.55,'#c8629a',1),(1,'#ffb27a',1))); c.paint(); g.ell(870,440,34); g.fill('#fff1c4'); 
    for x,w,h,co in((620,110,170,'#4b2f63'),(715,90,230,'#3f2857'),(800,120,150,'#4b2f63'),(900,90,200,'#3f2857')): g.rr(x,830-h,w,h+20,2); g.fill(co); g.poly([(x-10,832-h),(x+w/2,776-h),(x+w+10,832-h)]); g.fill('#5a2f55'); g.rr(x+w*.35,860-h,22,30,3); g.fill('#ffd873')
    c.restore(); g.rr(784,354,14,472,2); g.fill('#f4e8d2'); g.rr(634,582,312,14,2); g.fill('#f4e8d2'); g.shape(lambda:g.rr(590,846,400,28,8),'#fff6e2',dk('#fff6e2',.2),(4,10))
    for q,x in((1,560),(-1,1020)): 
        P=lambda:g.curve([(x-q*20,290),(x+q*120,290),(x+q*104,480),(x+q*50,640),(x+q*66,900),(x-q*30,900)],True,.4); g.shape(P,'#e8a13c',dk('#e8a13c'),(14*q,4),extra=lambda:[(c.move_to(x+q*(10+i*28),280),c.curve_to(x+q*(14+i*26),500,x+q*(4+i*12),640,x+q*(2+i*16),910),g.stroke(dk('#e8a13c',.3),6,.7)) for i in range(4)])
    g.shape(lambda:g.rr(530,268,520,26,13),'#7a4630',dk('#7a4630'),(4,8))
    frame_pic(g,70,330,210,270,'gran'); frame_pic(g,320,420,170,210,'eiffel'); frame_pic(g,120,650,230,170,'cheese')
    # wainscot, floor
    g.shape(lambda:g.rr(-20,1050,1120,330,2),'#f0dcb8',None); g.rr(-20,1040,1120,22,4); g.fill('#fff1d6'); 
    for k in range(6): g.shape(lambda:g.rr(20+k*182,1096,146,220,8),'#e6cda2',dk('#e6cda2',.16),(-7,-7)); 
    g.src(g.lin(0,1350,0,1920,(0,'#a8623c',1),(1,'#7f4430',1))); c.rectangle(-10,1350,1100,600); c.fill()
    for k in range(9): c.move_to(-600+k*280,1920); c.line_to(140+k*100,1350); g.stroke('#6f3a2b',5,.55)
    g.rr(-20,1336,1120,22,4); g.fill('#d8b98a')
    glow(g,540,150,900,.42,'#ffd98a'); g.src(g.lin(0,900,0,1920,(0,'#2a1238',0),(1,'#2a1238',.35))); c.paint(); return img(g)
def lampcord(): g=cv(); lamp(g,540,215,150); glow(g,540,250,420,.5); return img(g)
def entry():
    """front door from inside the hall, cold night outside"""
    g=cv(); c=g.c; g.src(g.lin(0,0,0,1400,(0,'#b5523f',1),(1,'#d0705a',1))); c.paint()
    for k in range(12): c.rectangle(k*92,0,46,1350); g.fill('#c4604c',.55)
    g.src(g.lin(0,1380,0,1920,(0,'#c99a63',1),(1,'#9c6a44',1))); c.rectangle(-10,1380,1100,600); c.fill()
    for r in range(5):
        for k in range(9): 
            y0=1380+r*r*18+r*46; y1=1380+(r+1)**2*18+(r+1)*46
            if (r+k)%2: f=lambda x,y:540+(x-540)*(1+(y-1380)/420); g.poly([(f(k*130-40,y0),y0),(f(k*130+90,y0),y0),(f(k*130+90,y1),y1),(f(k*130-40,y1),y1)]); g.fill('#8a4f3a',.6)
    g.shape(lambda:g.rr(300,420,480,970,18),'#f7ead2',dk('#f7ead2',.22),(12,8)); c.save(); c.rectangle(340,462,400,918); c.clip(); g.src(g.lin(0,462,0,1380,(0,'#1b2350',1),(.7,'#3f4a8f',1),(1,'#6470b4',1))); c.paint(); random.seed(5)
    for _ in range(26): g.ell(random.uniform(340,740),random.uniform(470,960),random.uniform(1.5,4)); g.fill('#ffffff',.9)
    g.ell(660,570,42); g.fill('#fff3c9'); g.ell(420,1360,190,120); g.fill('#24305f'); g.ell(690,1370,170,150); g.fill('#1d2850'); g.poly([(470,1390),(520,1180),(570,1180),(640,1390)]); g.fill('#8d8fc0'); c.restore()
    g.rr(-20,1366,330,24,4); g.fill('#f7ead2'); g.rr(770,1366,340,24,4); g.fill('#f7ead2')
    frame_pic(g,60,560,180,230,'eiffel'); 
    g.shape(lambda:g.rr(840,880,170,18,8),'#7a4630',dk('#7a4630'),(3,6)); 
    for i,x in enumerate((870,930,985)): g.shape(lambda:g.curve([(x-26,900),(x+22,900),(x+36,1100+i*20),(x,1130+i*20),(x-38,1100+i*20)],True,.6),('#3d5a80','#d9b24a','#5d8a66')[i],dk(('#3d5a80','#d9b24a','#5d8a66')[i]),(8,4))
    glow(g,540,60,760,.4); g.src(g.lin(0,1000,0,1920,(0,'#2a1238',0),(1,'#2a1238',.35))); c.paint(); return img(g)
def door(open_=0):
    """the open door leaf, drawn on its own layer"""
    g=cv(); c=g.c; w=400*(1-open_)+90*open_; P=lambda:g.poly([(340,462),(340+w,462-26*open_),(340+w,1380+44*open_),(340,1380)]) if open_<1.1 else None; g.shape(P,'#2d6a6d',dk('#2d6a6d'),(10,4)); 
    if open_<.5: 
        for y in(520,940): g.shape(lambda:g.rr(384,y,w-88,340,10),'#3b8284',dk('#2d6a6d',.35),(-7,-7))
        g.shape(lambda:g.ell(340+w-36,930,16),'#ffd34d','#d9962a',(4,4))
    return img(g)
def night():
    """garden at night: warm house window, dog house"""
    g=cv(); c=g.c; g.src(g.lin(0,0,0,1300,(0,'#141a45',1),(.6,'#2c3a86',1),(1,'#6a62b8',1))); c.paint(); random.seed(9)
    for _ in range(90): g.ell(random.uniform(0,1080),random.uniform(0,900),random.uniform(1.2,4)); g.fill('#fff6d8',random.uniform(.5,1))
    glow(g,250,330,380,.42,'#fff0bd'); g.shape(lambda:g.ell(250,330,92),'#fff3c9','#ecd79a',(20,14)); [ (g.ell(250+a,330+b,r),g.fill('#ecd79a',.8)) for a,b,r in((-30,-20,16),(24,30,20),(38,-26,10))]
    for x,y,rx,ry,co in((120,1260,330,190,'#25306b'),(560,1290,380,150,'#2b3878'),(1000,1250,300,220,'#25306b')): g.ell(x,y,rx,ry); g.fill(co)
    # tiny village
    for x,w,h in((40,70,80),(130,60,120),(205,80,70),(420,70,90)): g.rr(x,1150-h,w,h+80,2); g.fill('#1b2352'); g.poly([(x-8,1152-h),(x+w/2,1110-h),(x+w+8,1152-h)]); g.fill('#161c44'); g.rr(x+w*.4,1172-h,14,20,2); g.fill('#ffd873')
    # stone house on the right
    HS='#b9a58d'; g.shape(lambda:g.rr(620,470,520,900,4),HS,dk(HS,.3),(-26,0)); random.seed(2)
    for _ in range(44): x,y=random.uniform(630,1070),random.uniform(490,1340); g.rr(x,y,random.uniform(40,84),random.uniform(20,34),9); g.fill(mix(HS,random.choice(['#8d7a78','#d9c6a6']),.5),.75)
    g.poly([(560,490),(690,240),(1140,240),(1140,490)]); g.fill('#8a3f45'); [ (c.move_to(560+i*0+ (0),0),c.new_path()) for i in range(1)]
    for r in range(5):
        for k in range(16): y=280+r*46; x=560+(490-y)*.52+k*44+(22 if r%2 else 0); g.ell(x,y,24,17); g.fill('#a04c50' if (r+k)%3 else '#8f4149')
    g.rr(545,474,600,24,8); g.fill('#5e2a38')
    g.shape(lambda:g.rr(720,640,250,300,10),'#f4e8d2',dk('#f4e8d2'),(8,8)); g.src(g.lin(0,660,0,920,(0,'#ffe9a0',1),(1,'#ffb84d',1))); c.rectangle(740,660,210,260); c.fill()
    for q,x in((0,640),(1,976)): g.shape(lambda:g.rr(x,636,74,308,6),'#4a78b0',dk('#4a78b0'),(6,6)); [ (g.rr(x+12,660+i*28,50,9,4),g.fill('#3a5f92')) for i in range(10)]
    g.rr(838,660,12,260,1); g.fill('#f4e8d2'); g.rr(740,780,210,12,1); g.fill('#f4e8d2'); g.shape(lambda:g.rr(700,936,290,40,10),'#7a4630',dk('#7a4630'),(5,10)); random.seed(4)
    for i in range(16): x=712+i*17; y=random.uniform(900,934); g.ell(x,y+8,14,12); g.fill('#3f7a4d'); g.ell(x,y,11); g.fill(random.choice(['#f25f7a','#ff9db0','#ffd34d']))
    # grass
    g.src(g.lin(0,1300,0,1920,(0,'#3f7f6d',1),(1,'#1f4a55',1))); c.new_path(); c.move_to(-10,1330); c.curve_to(300,1270,760,1300,1100,1340); c.line_to(1100,2000); c.line_to(-10,2000); c.close_path(); c.fill()
    g.src(g.rad(845,1420,420,(0,'#ffd873',.45),(1,'#ffd873',0))); c.save(); c.rectangle(0,1310,1080,700); c.clip(); c.paint(); c.restore(); random.seed(8)
    for _ in range(80): x,y=random.uniform(0,1080),random.uniform(1370,1900); c.move_to(x,y); c.curve_to(x-3,y-14,x-8,y-24,x-10,y-30); c.move_to(x,y); c.curve_to(x+3,y-14,x+8,y-22,x+11,y-27); g.stroke('#5fa684',4.5,.55)
    glow(g,845,790,460,.45); return img(g)
def doghouse():
    g=cv(); c=g.c; WD='#c9743f'; x=60; g.src(g.rad(300,1530,1,(0,'#0d1030',0),(1,'#0d1030',0))); c.save(); c.translate(270,1530); c.scale(290,40); c.arc(0,0,1,0,2*pi); g.src('#0d1430',.45); c.fill(); c.restore()
    g.shape(lambda:g.rr(x,1180,400,350,8),WD,dk(WD),(24,6),extra=lambda:[(c.move_to(0,1240+i*58),c.line_to(900,1240+i*58),g.stroke(dk(WD,.35),6)) for i in range(5)]); g.curve([(x+100,1532),(x+100,1360),(x+200,1270),(x+300,1360),(x+300,1532)],False,.9); g.fill('#3a1c2c')
    g.shape(lambda:g.poly([(x-50,1200),(x+200,1010),(x+450,1200),(x+410,1240),(x+200,1080),(x-10,1240)]),'#e23d4b',dk('#e23d4b'),(6,14),lt('#e23d4b',.4),(-6,-8)); g.poly([(x+20,1200),(x+200,1080),(x+380,1200)]); g.fill(WD); g.shape(lambda:g.rr(x+112,1184,176,58,12),'#fff3d6',dk('#fff3d6'),(4,6)); return img(g)
def street():
    """sunny town square, the station is right there"""
    g=cv(); c=g.c; g.src(g.lin(0,0,0,1200,(0,'#5cb8ea',1),(1,'#cfeef7',1))); c.paint(); 
    for x,y,s in((180,250,1),(820,180,1.25),(560,420,.7)): 
        for a,b,r in((-70,10,44),(-20,-16,60),(46,-4,52),(92,16,36)): g.ell(x+a*s,y+b*s,r*s,r*s*.8); g.fill('#ffffff',.95)
    # far houses
    for x,w,h,co in((-40,190,430,'#f1cfa4'),(140,150,360,'#e9b89a'),(890,220,440,'#f1cfa4')):
        g.shape(lambda:g.rr(x,1180-h,w,h+100,2),co,dk(co,.15),(18,0)); g.poly([(x-6,1182-h),(x+16,1112-h),(x+w-16,1112-h),(x+w+6,1182-h)]); g.fill('#6f7fa3')
        for r in range(int(h//110)):
            for k in range(int(w//62)): g.rr(x+20+k*60,1210-h+r*104,30,58,4); g.fill('#7fa9c4'); g.rr(x+14+k*60,1206-h+r*104,8,66,2); g.fill('#5d8a9b'); g.rr(x+48+k*60,1206-h+r*104,8,66,2); g.fill('#5d8a9b')
    # la gare
    ST='#f5dfb6'; g.shape(lambda:g.rr(300,700,600,560,4),ST,dk(ST,.16),(26,0)); g.shape(lambda:g.curve([(400,704),(430,560),(600,490),(770,560),(800,704)],True,.55),ST,dk(ST,.16),(20,4)); g.rr(284,690,632,30,5); g.fill('#fff1d4'); 
    g.ell(600,606,64); g.fill('#fff1d4'); g.ell(600,606,54); g.fill('#ffffff'); g.ell(600,606,54); g.stroke('#2b3a67',9); c.move_to(600,606); c.line_to(600,570); c.move_to(600,606); c.line_to(624,618); g.stroke('#2b3a67',7)
    for k in range(3): x=350+k*180; g.curve([(x,1260),(x,1000),(x+70,900),(x+140,1000),(x+140,1260)],False,.9); g.fill('#7fb2cf'); c.move_to(x+70,905); c.line_to(x+70,1260); c.move_to(x,1040); c.line_to(x+140,1040); g.stroke('#2b3a67',7)
    g.src(g.lin(0,1240,0,1920,(0,'#e8d9bd',1),(1,'#c7ab8a',1))); c.rectangle(-10,1240,1100,700); c.fill()
    for r in range(8): y=1240+r*r*9+r*26; c.move_to(0,y); c.line_to(1080,y); g.stroke('#b89a7a',4,.5)
    for k in range(13): c.move_to(540+(k-6)*110,1240); c.line_to(540+(k-6)*330,1920); g.stroke('#b89a7a',4,.4)
    # trees + lamp
    for x,s in((90,1),(1010,1.1)):
        g.limb((x,1330),(x+4,1180),(x-2,1050),34*s,22*s,'#7a5240',dk('#7a5240'),(8,0)); 
        for a,b,r in((-60,0,92),(50,-20,98),(0,-90,104),(-20,40,80)): g.shape(lambda:g.ell(x+a*s,980+b*s,r*s),'#5da564',dk('#5da564',.22),(18,20),lt('#5da564',.4),(-12,-12),ha=.5)
    glow(g,120,80,900,.35,'#fff2c0'); return img(g)
def garesign():
    g=cv(); c=g.c; return img(g)
if __name__=='__main__':
    im=[dining(),entry(),night(),street()]; dh=doghouse(); a=dh[...,3:]/255.; im[2]=(im[2]*(1-a)+dh*1.0).clip(0,255).astype(np.uint8)
    cv2.imwrite('../test/bgs.jpg',np.hstack([cv2.resize(i[...,:3],(500,889),interpolation=cv2.INTER_AREA) for i in im]))
