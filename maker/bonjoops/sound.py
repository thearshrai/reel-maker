"""All sounds are made here with math. No samples, no licence needed."""
import numpy as np
from scipy.signal import lfilter,butter,sosfilt
SR=48000; rng=np.random.default_rng(1)
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def nz(d): return rng.standard_normal(int(d*SR))
def fm(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
def norm(x,p=.8): return x/(np.abs(x).max()+1e-9)*p
def pluck(f,d=.5,br=1.0): t=T(d); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3.2*k)/br)/k**1.2 for k in range(1,7))*np.minimum(1,t/.003)
def bell(f,d=1): t=T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in((1,1,4),(2.0,.5,6),(2.76,.35,8),(5.4,.18,12)))
def reed(f,d): t=T(d); v=1+.004*np.sin(2*np.pi*5.5*t); x=sum(np.sin(2*np.pi*f*k*t*q+.3*k)/k**1.1 for k in range(1,9) for q in(1,1.006)); return lp(x,3200)*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def fx(n):
    if n=='gavel': t=T(.5); return norm(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((180,22),(410,34),(930,60)))+.5*bp(nz(.5),300,3000)*np.exp(-t*70),.95)
    if n=='pop': t=T(.13); return norm(fm(300+900*t/.13)*np.exp(-t*28),.6)
    if n=='whoosh': t=T(.42); e=np.sin(np.pi*t/.42)**2; return norm(bp(nz(.42),400,2600)*e,.45)
    if n=='boing': t=T(.7); return norm(fm(210+120*np.exp(-t*3)*np.sin(2*np.pi*13*t*np.exp(-t*.4))+130*t)*np.exp(-t*4),.65)
    if n=='ding': return norm(bell(1318,1.1),.55)
    if n=='sparkle': x=np.zeros(int(1.2*SR)); [x.__setitem__(slice(int(i*.06*SR),int(i*.06*SR)+int(.6*SR)),x[int(i*.06*SR):int(i*.06*SR)+int(.6*SR)]+bell(f,.6)) for i,f in enumerate([1568,1976,2349,3136,3951])]; return norm(x,.45)
    if n=='thunder': t=T(1.6); return norm(lp(nz(1.6),260)*np.exp(-t*2.2)*(1+.6*np.sin(2*np.pi*7*t))+.35*bp(nz(1.6),800,5000)*np.exp(-t*24),.95)
    if n=='door': t=T(.7); return norm(lp(nz(.7),500)*np.exp(-t*14)+np.sin(2*np.pi*(95-30*t)*t)*np.exp(-t*9),.95)
    if n=='snip': x=np.zeros(int(.42*SR)); 
    if n=='snip':
        for k in(0,.17):
            i=int(k*SR); t=T(.12); x[i:i+len(t)]+=bp(nz(.12),3500,9500)*np.exp(-t*55)+.5*np.sin(2*np.pi*5200*t)*np.exp(-t*60)
        return norm(x,.5)
    if n=='gallop':
        x=np.zeros(int(1.0*SR)); t=T(.09)
        for k in(0,.11,.22,.42,.53,.64): i=int(k*SR); x[i:i+len(t)]+=sum(np.sin(2*np.pi*f*t)*np.exp(-t*48) for f in(620+rng.uniform(-60,60),1240))
        return norm(x,.6)
    if n=='neigh':
        d=1.05; t=T(d); f=(1150-560*(t/d)**.8)*(1+.13*np.sin(2*np.pi*(17-5*t)*t)); s=np.cumsum(f)/SR; saw=2*(s%1)-1; e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.25)*(.7+.3*np.sin(2*np.pi*17*t)); return norm(bp(saw+.25*nz(d),700,4200)*e,.42)
    if n=='tick': t=T(.05); return norm(np.sin(2*np.pi*1900*t)*np.exp(-t*140),.35)
    if n=='tock': t=T(.05); return norm(np.sin(2*np.pi*1300*t)*np.exp(-t*140),.35)
    if n=='sting': # dun dun
        x=np.zeros(int(1.3*SR))
        for i,(k,f) in enumerate([(0,146.8),(.22,110)]): j=int(k*SR); t=T(1.0); x[j:j+len(t)]+=sum(np.sin(2*np.pi*f*m*t)/m for m in range(1,9))*np.exp(-t*4.5)
        return norm(lp(x,1800),.75)
    if n=='hop': t=T(.16); return norm(fm(240+500*t/.16)*np.sin(np.pi*t/.16),.35)
    if n=='toast': a=fx('boing')[:int(.25*SR)]*.7; b=fx('ding'); x=np.zeros(int(1.2*SR)); x[:len(a)]+=a; x[int(.05*SR):int(.05*SR)+len(b)]+=b*.8; return x
    if n=='scratch': t=T(.45); f=900+700*np.sin(2*np.pi*4.4*t); return norm(bp(nz(.45),600,5200)*(.5+.5*np.sin(2*np.pi*np.cumsum(f)/SR/14))*np.exp(-t*3.2),.5)
    if n=='siren': t=T(1.3); f=np.where((t*2.4)%1<.5,950,710); x=fm(f)+.35*fm(f*2); return norm(lp(x,3000)*np.minimum(1,t/.02)*np.minimum(1,(1.3-t)/.15),.3)
    if n=='power': t=T(1.1); f=180*2**(t*2.2); return norm(sum(fm(f*k)/k for k in(1,2,3))*np.minimum(1,t/.05)*np.minimum(1,(1.1-t)/.3)*(1+.4*np.sin(2*np.pi*14*t)),.42)
    if n=='womp':
        x=np.zeros(int(1.5*SR))
        for i,(k,f,d) in enumerate([(0,233,.3),(.32,220,.3),(.64,207,.8)]): j=int(k*SR); t=T(d); g=f*(1+.02*np.sin(2*np.pi*6*t)); x[j:j+len(t)]+=lp(sum(fm(g*m)/m for m in range(1,8)),900+300*np.sin(1))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.12)
        return norm(x,.55)
    if n=='jet': t=T(1.8); e=np.sin(np.pi*np.minimum(1,t/1.8))**1.5; return norm((bp(nz(1.8),120,1400)+.3*fm(420-160*t))*e,.5)
    if n=='munch':
        x=np.zeros(int(.8*SR))
        for k in(0,.2,.42): j=int(k*SR); t=T(.11); x[j:j+len(t)]+=bp(nz(.11),500,3600)*np.exp(-t*34)*(1+.8*np.sin(2*np.pi*70*t))
        return norm(x,.6)
    if n=='run':
        x=np.zeros(int(.9*SR))
        for k in range(8): j=int(k*.105*SR); t=T(.05); x[j:j+len(t)]+=np.sin(2*np.pi*(260 if k%2 else 320)*t)*np.exp(-t*70)
        return norm(x,.5)
    raise KeyError(n)
N=lambda m:440*2**((m-69)/12)
def music(dur,mood='cafe'):
    bpm={'cafe':176,'spooky':150,'quiz':132,'bistro':112}[mood]; b=60/bpm; x=np.zeros(int((dur+2)*SR)); 
    def add(s,at,g): i=int(at*SR); j=min(len(x),i+len(s)); (x.__setitem__(slice(i,j),x[i:j]+s[:j-i]*g) if i<len(x) else None)
    if mood=='bistro': # slow swing: walking bass, soft chords, a lazy accordion
        bass=[45,48,52,50, 50,53,57,55, 52,56,59,56, 45,52,48,47]; ch=[(57,60,64,67),(57,60,65,69),(56,59,62,64),(57,60,64,67)]; mel=[(76,1.5),(74,.5),(72,1),(69,1),(74,1.5),(77,.5),(76,2),(71,1.5),(74,.5),(72,1),(71,1),(69,3),(0,1)]
        at=0;k=0
        while at<dur:
            add(pluck(N(bass[k%16]),.8,1.6),at,.95)
            if k%2: [add(pluck(N(n),.35,.7),at+b*.02*i,.16) for i,n in enumerate(ch[(k//4)%4])]; add(bp(nz(.05),5000,11000)*np.exp(-T(.05)*70),at,.05); add(bp(nz(.04),5000,11000)*np.exp(-T(.04)*90),at+b*.66,.03)
            at+=b;k+=1
        at=4*b;k=0
        while at<dur:
            n,l=mel[k%len(mel)]
            if n: add(reed(N(n),l*b*.95),at,.09)
            at+=l*b;k+=1
        return norm(x[:int(dur*SR)],.7)
    if mood=='quiz':
        seq=[57,60,64,60,57,60,65,60]; k=0; at=0
        while at<dur: add(pluck(N(seq[k%8]),.35),at,.5); add(pluck(N(seq[k%8]-12),.3),at,.35) if k%4==0 else None; at+=b/2; k+=1
    else:
        ch=[(45,(57,60,64)),(45,(57,60,64)),(50,(57,62,65)),(50,(57,62,65)),(52,(56,59,64)),(52,(56,59,62)),(45,(57,60,64)),(52,(56,59,64))] if mood=='cafe' else [(38,(62,65,69)),(38,(62,65,68)),(43,(62,67,70)),(37,(61,64,67)),(38,(62,65,69)),(34,(62,65,70)),(37,(61,64,67)),(37,(61,64,70))]
        mel=[(76,1),(75,1),(76,1),(81,2),(76,1),(77,1),(76,1),(74,1),(77,3),(76,1),(74,1),(71,1),(68,2),(71,1),(72,1),(71,1),(69,1),(71,3)] if mood=='cafe' else [(74,2),(69,1),(74,2),(68,1),(70,1),(69,1),(67,1),(64,3),(74,2),(77,1),(77,1),(76,1),(74,1),(73,3),(70,3)]
        at=0;k=0
        while at<dur:
            r,c=ch[k%8]; add(pluck(N(r),.7,1.4),at,.95)
            for q in(1,2): [add(pluck(N(n),.22,.6),at+q*b,.27) for n in c]
            at+=3*b;k+=1
        at=0;k=0
        while at<dur:
            n,l=mel[k%len(mel)]
            if mood=='cafe': add(reed(N(n),l*b*.92),at,.13)
            else: t=T(l*b*.95); add(fm(N(n)*(1+.012*np.sin(2*np.pi*5.5*t)))*np.minimum(1,t/.06)*np.minimum(1,(l*b*.95-t)/.08),at,.34)
            at+=l*b;k+=1
    return norm(x[:int(dur*SR)],.7)
