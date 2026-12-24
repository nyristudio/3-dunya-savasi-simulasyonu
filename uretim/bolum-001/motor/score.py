import sys; sys.path.insert(0,'/home/claude/ww3/engine')
from snd import *; from tl import VO,S,END
A='/home/claude/ww3/audio/'; T=END+1.0
vo,fx,mu=Mix(T),Mix(T),Mix(T)
# ================= SES
GA=float(os.environ.get('GA','0')); YT=os.environ.get('YAYIN')=='youtube'   # YouTube: "Her takip" yerine "Her abone"
src={k:dec(A+k+'.mp3') for k in ('ogul','vo1','vo2','vo3')}
if YT:
    src['abone']=dec(A+'abone_a.wav'); i=[k for k,v in enumerate(VO) if v[0]=='vo3' and abs(v[1]-9.36)<.01][0]
    VO=VO[:i]+[('vo3',9.36,11.58,48.10),('abone',0,2.26,50.32),('vo3',13.78,15.80,52.52)]+VO[i+1:]
def seg(k,a,b,fi=.006,fo=.05):
    x=src[k][int(a*SR):int(b*SR)].copy(); n=int(fi*SR); x[:n]*=np.linspace(0,1,n)[:,None]; n=int(fo*SR); x[-n:]*=np.linspace(1,0,n)[:,None]; return x
def comp(x,thr=-22,ratio=3.,att=.006,rel=.12,mk=0.):
    e=np.abs(x).max(1); from scipy.signal import lfilter
    a=np.exp(-1/(rel*SR)); s=lfilter([1-a],[1,-a],np.maximum(e,0)); s=np.maximum(s,lfilter([1-np.exp(-1/(att*SR))],[1,-np.exp(-1/(att*SR))],e)); l=20*np.log10(s+1e-6); g=np.where(l>thr,(thr-l)*(1-1/ratio),0)+mk; return x*db(g)[:,None]
def anl(x):
    y=hp(x,72,2); y=y+bp(y,95,190)*.26+bp(y,2300,5200)*.55+hp(y,8000)*.22; y=comp(y,-24,3.2,mk=6.); y=y/np.abs(y).max()*.80; return y
def phone(x,g=1.):
    m=x.mean(1); y=bp(bp(m,420,3100,3),420,3100,2); y=y/np.abs(y).max(); y=np.tanh(y*2.6)*.8; t=np.arange(len(y))/SR; y*=1-.10*(np.sin(2*np.pi*7.3*t)>.93); y=y+bp(noise(len(y)/SR,1)[:,0][:len(y)],700,2900)*.012; return st(y)*g
P_=[]
for i,(k,a,b,t) in enumerate(VO):
    if k=='vo3' and abs(a-17.55)<.01: a,t=17.622,t+.072
    x=seg(k,a,b); y=phone(x,.62) if k=='ogul' else anl(x)
    if YT and abs(t-48.10)<.01: y=y*db(-2.6)
    if k=='abone': y=comp(y,-20,2.5); y=y/np.abs(y).max()*.80; y=y*db(-19.0-20*np.log10(np.sqrt((y[int(.08*SR):int(2.1*SR)]**2).mean())/1.0+1e-9)+GA)
    vo.add(y,t); P_.append((t,b-a))
    if k!='ogul': fx.add(verb(y,1.5,.0,3800)[:, :]*0+0,t) if False else None
dry=vo.x.copy()
w=np.stack([fftconvolve(dry[:,c],ir(1.3,3600,.028,7)[:,c])[:len(dry)] for c in (0,1)],1); vo.x=dry+hp(w,220)*.030
# ================= EFEKTLER
def crackle(sec,dens=26,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); x=np.zeros(n+4000)
    for i in range(int(sec*dens)): p=r.integers(0,n); L=int(r.integers(40,900)); x[p:p+L]+=r.standard_normal(L)*np.exp(-np.arange(L)/(L*.22))*r.random()**2.2
    y=x[:n]; return np.stack([bp(y,600,6500),bp(np.roll(y,311),500,5800)],1)
def sea(sec,seed=2,dark=1500):
    r=np.random.default_rng(seed); t=tt(sec); x=noise(sec); s=.45+.3*np.sin(2*np.pi*.17*t+1)+.25*np.sin(2*np.pi*.31*t+2.2); return lp(x,dark)*np.clip(s,.1,1.2)[:,None]*1.1+bp(x,1500,6000)*np.clip(s-.45,0,1)[:,None]*.5
def rainb(sec): t=tt(sec); return bp(noise(sec),1400,9000)*.16+crackle(sec,60,8)*.18
def env(x,a,r):
    n=len(x); e=np.ones(n); i=max(1,int(a*SR)); e[:i]=np.linspace(0,1,i)**1.3; j=max(1,int(r*SR)); e[-j:]*=np.linspace(1,0,j)**1.3; return x*e[:,None]
def expl(sec=4.5,g=1.):
    t=tt(sec); n=noise(sec); c=hp(n,1200)*np.exp(-t*26)[:,None]*1.1; m=bp(n,120,1800)*np.exp(-t*3.2)[:,None]*1.9; l=lp(n,120)*np.exp(-t*1.35)[:,None]*6; s=np.sin(2*np.pi*np.cumsum(30+50*np.exp(-t*5))/SR)*np.exp(-t*1.6)*1.3; d=crackle(sec,90,33)*np.exp(-t*1.1)[:,None]*np.clip(t*5,0,1)[:,None]*1.2; return sat((c+m+l+st(s)+d)*.7,1.9)*g
def whoosh(sec=.7,f0=300,f1=3200,g=1.,pk=.6):
    t=tt(sec); u=t/sec; e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.5); f=np.where(u<pk,f0+(f1-f0)*(u/pk)**1.5,f1-(f1-f0*1.2)*((u-pk)/(1-pk))); n=noise(sec); fs=np.geomspace(min(f0,f1)*.8,max(f0,f1)*1.2,7); b=np.stack([bp(n,x*.75,min(x*1.35,20000)) for x in fs]); i=np.interp(np.log(f),np.log(fs),np.arange(7)); k=np.minimum(i.astype(int),5); r=(i-k)[:,None]; q=np.arange(len(t)); y=(b[k,q]*(1-r)+b[k+1,q]*r)*e[:,None]; p=np.linspace(-.7,.7,len(t)); return y*np.stack([1-np.clip(p,0,1)*.7,1+np.clip(p,-1,0)*.7],1)*g
def clunk(g=1.,seed=0):
    r=np.random.default_rng(seed); t=tt(.5); f=r.uniform(80,150); y=np.sin(2*np.pi*f*t)*np.exp(-t*22)+.5*np.sin(2*np.pi*f*3.17*t)*np.exp(-t*35)+bp(noise(.5),900,4200)[:,0]*np.exp(-t*70)*1.4; return pan(y*g,r.uniform(-.7,.7))
def ping(f=1180,g=1.): t=tt(1.8); return verb(st(np.sin(2*np.pi*f*t)*np.exp(-t*5)*(1-np.exp(-t*300))+.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*9)),3.2,.55,5200,.03,3)*g
def heartb(g=1.):
    t=tt(.75); a=np.sin(2*np.pi*np.cumsum(38+34*np.exp(-t*28))/SR)*np.exp(-t*12); d=int(.24*SR); y=a.copy(); y[d:]+=a[:-d]*.72; return st(sat(y,1.6))*g
def horn_ship(sec=2.6,f=62,g=1.):
    t=tt(sec); y=np.zeros((len(t),2))
    for m,a in ((1,1),(1.498,.7),(2.003,.6),(3.01,.35),(4.02,.22),(5.05,.14)):
        for d,p in ((-.004,-.5),(.005,.5)): y+=pan(np.sin(2*np.pi*f*m*(1+d)*t+m)*a,p)
    e=np.clip(t/.25,0,1)*np.clip((sec-t)/.7,0,1); y=sat(y*.5,2.2)*e[:,None]+bp(noise(sec),200,900)*e[:,None]*.06; return verb(y,4.,.6,2600,.04,5)*g
def siren(sec=6.,g=1.):
    t=tt(sec); f=250+250*(1-np.cos(2*np.pi*t/5.2))/2; ph=np.cumsum(f)/SR; y=np.sign(np.sin(2*np.pi*ph))*.4+np.sin(2*np.pi*ph)*.6; y=bp(y,300,1900); return verb(env(st(y),.8,1.2),4.5,.9,2200,.06,6)*g
def buzz(sec=.62,g=1.):
    t=tt(sec); y=np.sign(np.sin(2*np.pi*158*t))*.5+np.sin(2*np.pi*158*t); y=bp(y,110,1500)*(.8+.2*np.sin(2*np.pi*23*t)); r=bp(noise(sec,1)[:,0],1800,6000)*(np.sin(2*np.pi*158*t)>.6)*.30; e=np.clip(t/.02,0,1)*np.clip((sec-t)/.03,0,1); return st((y+r)*e)*g
def lamp(g=1.): 
    t=tt(.5); y=(np.sin(2*np.pi*100*t)+.6*np.sign(np.sin(2*np.pi*200*t)))*.2; y+=bp(noise(.5,1)[:,0],2500,8000)*.6*np.exp(-t*60); return st(bp(y,90,6000)*(np.sin(2*np.pi*14*t)>-.2)*np.exp(-t*3))*g
def chain(g=1.,seed=4):
    r=np.random.default_rng(seed); o=np.zeros((int(1.5*SR),2))
    for i in range(11): p=int((.02+i*.085+r.random()*.03)*SR); t=tt(.35); f=r.uniform(900,2600); y=sum(np.sin(2*np.pi*f*q*t+q)*np.exp(-t*(18+9*q))/q for q in (1,2.76,5.4)); y+=np.sin(2*np.pi*170*t)*np.exp(-t*30)*.8; y=pan(y*r.uniform(.3,1),r.uniform(-.6,.6)); o[p:p+len(y)]+=y[:len(o)-p]
    return verb(o*.4,2.,.4,4200)*g
def tick(g=1.,f=2300): t=tt(.08); return st((np.sin(2*np.pi*f*t)*np.exp(-t*110)+bp(noise(.08,1)[:,0],2000,9000)*np.exp(-t*220)*.8))*g
def pop(g=1.): t=tt(.22); return st(np.sin(2*np.pi*np.cumsum(420+620*np.clip(t/.07,0,1))/SR)*np.exp(-t*20))*g
def powerdown(sec=1.5,g=1.): t=tt(sec); f=24+190*np.exp(-t*2.6); ph=np.cumsum(f)/SR; y=(2*(ph%1)-1)*.5+np.sin(2*np.pi*ph); return st(lp(y,1400)*np.exp(-t*1.7))*g+bp(noise(sec),200,2500)*np.exp(-t*5)[:,None]*.3*g
def creak(sec=1.5,g=1.,seed=9):
    r=np.random.default_rng(seed); t=tt(sec); f=170+60*np.sin(2*np.pi*.7*t+1)+25*np.cumsum(r.standard_normal(len(t)))/np.sqrt(SR); y=np.sin(2*np.pi*np.cumsum(f)/SR+3*np.sin(2*np.pi*np.cumsum(f*1.51)/SR)); return verb(env(st(bp(y,200,2600)),.3,.6),3.5,.8,2400)*g
def proj(sec): 
    n=int(sec*SR); y=np.zeros(n); r=np.random.default_rng(3)
    for i in range(int(sec*16)): p=int(i/16*SR); L=min(900,n-p); y[p:p+L]+=r.standard_normal(L)*np.exp(-np.arange(L)/170)*(.7+.3*(i%2))
    return st(bp(y,900,5200))*.35+bp(noise(sec),300,3000)*.03
# --- 0-3 mutfak
fx.add(env(rainb(3.2),.05,.1),0,.34); t_=tt(3.1); fx.add(env(st(np.sin(2*np.pi*50*t_)*.5+np.sin(2*np.pi*100*t_)*.25),.05,.1),0,.030); fx.add(tick(.25,1500),.06)
fx.add(env(riser(1.5,.5,150,3000),.0,.004),1.50); fx.add(revswell(env(gong('gong_hit_f',.7,1.)[:int(1.6*SR)],.002,.3)),1.40,.30)
# --- 3 gemi
fx.add(boom(4.5,70,26),3.0,.95); fx.add(expl(3.,.45),3.0); fx.add(env(sea(5.1,2,1300),.02,.6),3.0,.42); fx.add(env(lp(noise(5.1),240)*1.6+crackle(5.1,34)*.8,.02,.7),3.0,.42); fx.add(env(bp(noise(5.),380,1200)*(.5+.5*np.sin(2*np.pi*.4*tt(5.)))[:,None],.3,.8),3.0,.16)
fx.add(expl(5.,1.15),5.04); fx.add(verb(expl(2.5,.6),4.5,.9,1400),5.10,.35)
# --- 7.9 isimler
fx.add(env(lp(sea(3.1,5,600),500),.3,.5),7.85,.34)
for i in range(23): fx.add(tick(.085+.03*(i%2),1900+35*i),7.92+i*.058)
fx.add(heartb(.55),8.75); fx.add(heartb(.60),9.75)
# --- 10.85 uzay
fx.add(env(lp(noise(3.6),150)*3,.5,.15),10.85,.30); r_=np.random.default_rng(2)
for i in range(20): q=(i/19)**.72; fx.add(clunk(.16+.20*q,i),12.42+1.52*q+r_.uniform(-.02,.02))
fx.add(powerdown(1.6,.85),13.84); 
# --- 14.55 harita
fx.add(boom(2.6,72,38),14.58,.46); fx.add(boom(2.6,84,42),15.27,.46); fx.add(siren(6.2,.055),14.75)
for j in range(9): fx.add(whoosh(.62,260,2600+140*j,.15),15.50+j*.115)
fx.add(whoosh(1.9,120,1500,.26,.72),18.75); fx.add(ping(880,.22),19.88); fx.add(ping(1320,.12),19.98); fx.add(tick(.5,1200),19.89)
fx.add(env(riser(2.0,.34,160,5200),0,.004),19.40); fx.add(revswell(env(gong('gong_hit_ff',.62)[:int(2.*SR)],.002,.4)),19.40,.42)
# --- 21.6 baslik
fx.add(boom(5.2,86,34,1.05),21.58); fx.add(expl(3.0,.42),21.58); fx.add(verb(norm(rs(rd(V+'Percussion/Anvil_Hit1_v3_Sum.wav') if os.path.exists(V+'Percussion/Anvil_Hit1_v3_Sum.wav') else gong('gong_hit_ff_hard',1.1),.55)),4.,.6,3000),21.585,.34)
fx.add(env(crackle(2.9,40,12),.1,.5),21.6,.30); fx.add(whoosh(.8,2400,240,.38,.25),24.05)
# --- 24.45 1915
fx.add(env(proj(3.75),.05,.12),24.45,.34); fx.add(env(bp(noise(3.8),250,900)*(.6+.4*np.sin(2*np.pi*.35*tt(3.8)))[:,None],.4,.3),24.45,.12)
for a0,g in ((25.35,.50),(26.9,.42),(27.45,.34)): fx.add(verb(lp(expl(2.2,1.),420),4.,.9,900),a0,g)
# --- 28.1 bugun
fx.add(expl(3.0,.38),28.09); fx.add(boom(3.4,78,36),28.10,.66); fx.add(env(rainb(2.4),.02,.25),28.1,.20); fx.add(verb(lp(expl(2.4,1.),700),5.,1.,1500),28.95,.34)
# --- 30.3 yeralti
for a_ in (30.42,30.52,30.64): fx.add(lamp(.42),a_)
fx.add(clunk(.7,41),30.72); t_=tt(8.2); fx.add(env(st(np.sin(2*np.pi*50*t_)*.6+np.sin(2*np.pi*100.3*t_)*.35+np.sin(2*np.pi*150*t_)*.12)+lp(noise(8.2),200)*.9,.4,.4),30.35,.052); fx.add(whoosh(2.4,900,90,.20,.2),30.75)
for i in range(8): fx.add(verb(tick(.30,1650 if i%2 else 1250),1.4,.35,3500),31.6+i*.5)
fx.add(boom(2.4,58,30),34.35,.42); fx.add(heartb(.75),34.55); fx.add(heartb(.8),35.35); fx.add(whoosh(.5,300,1500,.16),35.52); fx.add(env(bp(noise(1.5),700,3500)*np.clip(np.sin(2*np.pi*2.3*tt(1.5)),0,1)[:,None],.2,.4),36.0,.05); fx.add(boom(3.,60,26),37.86,.60)
# --- 38.4 A / 42.6 B
fx.add(expl(2.4,.42),38.38); fx.add(boom(3.6,74,28),38.38,.80); fx.add(chain(.42),38.75); fx.add(env(sea(9.7,9,900),.2,.3),38.4,.28); fx.add(whoosh(.45,300,3000,.32),42.30)
fx.add(boom(3.6,66,27),42.60,.80); fx.add(horn_ship(3.0,58,.62),42.66); fx.add(env(sea(5.4,12,1100),.2,.3),42.6,.16)
for a_,p in ((43.5,.5),(44.9,-.6),(46.6,.2)): # marti
    t_=tt(.42); f=1500+700*np.sin(np.pi*t_/.42)**.6-900*(t_/.42)**2; y=np.sin(2*np.pi*np.cumsum(f)/SR+2.*np.sin(2*np.pi*np.cumsum(f*.5)/SR))*np.sin(np.pi*t_/.42); fx.add(verb(pan(y,p),2.,.6,4500),a_,.030)
fx.add(env(riser(1.1,.55,200,4200),0,.004),46.95)
# --- 48 / 50.27 / 52.47 kurallar
for i,a_ in enumerate((48.05,50.27,52.47)): fx.add(boom(3.,78+5*i,28),a_,.85+.07*i); fx.add(expl(1.8,.30+.05*i),a_); fx.add(pop(.30),a_+.02); fx.add(whoosh(.42,300,3400,.34),a_-.34)
for i in range(9): fx.add(pop(.055),48.5+i*.17); fx.add(pop(.05),50.75+i*.17)
fx.add(powerdown(1.2,.42),54.42)
# --- 54.6 radar
fx.add(env(st(np.sin(2*np.pi*60*tt(3.8))*.5+np.sin(2*np.pi*180*tt(3.8))*.12)+bp(noise(3.8),2500,7000)*.05,.1,.1),54.62,.075); fx.add(ping(620,.13),54.72); fx.add(tick(.3,900),54.64)
for i in range(4): fx.add(ping(1180,.40-.02*i),55.82+i*.62); fx.add(tick(.28,3000),55.82+i*.62)
# --- 58.3 hayalet
fx.add(env(sea(2.5,21,800),.1,.05),58.25,.46); fx.add(horn_ship(1.75,46,.60),58.42); fx.add(creak(1.3,.13),59.15); fx.add(lamp(.35),59.64); fx.add(clunk(.5,77),59.92)
# --- 60.55 telefon
fx.x[int(60.52*SR):int(60.56*SR)]*=np.linspace(1,0,int(60.56*SR)-int(60.52*SR))[:,None]; fx.x[int(60.56*SR):]=0
fx.add(buzz(.62,.36),60.56); fx.add(buzz(.40,.36),61.61); fx.add(env(rainb(3.8),.1,.02),60.56,.22); fx.add(tick(.35,1700),62.0); fx.add(env(bp(noise(2.3),500,3000),.02,.02),62.0,.014); fx.add(heartb(.55),62.55); fx.add(heartb(.62),63.35); fx.add(env(riser(1.0,.30,300,5000),0,.003),63.29)
# --- 64.45 kapanis
fx.add(boom(3.,72,25),64.47,1.0); fx.add(gong('gong_hit_f',.55),64.47,.22)
for i in range(3): fx.add(heartb(.55),65.15+i*.87)
for i in range(8): fx.add(tick(.10,1500 if i%2 else 1150),64.9+i*.25)
# ================= MUZIK (Re minor / hicaz)
def pad(ch,t,dur,g,insts=('vc','va'),att=.8,rel=1.2):
    for i,m in enumerate(ch): mu.add(note(insts[min(i*len(insts)//len(ch),len(insts)-1)],m,dur,1.,att,rel,start=.15,p=(-.5,.4,-.25,.55,0)[i%5]),t,g)
# acilis: tek uzak keman + kontrbas
mu.add(note('cb',38,2.9,1.,1.0,.12),.10,.22); mu.add(note('vnp',81,1.9,1.,1.0,.12,p=.3),1.10,.075); mu.add(note('vnp',82,1.0,1.,.7,.08,p=-.3),2.0,.055)
# gemi
for m,g in ((38,.42),(45,.22),(50,.20)): mu.add(note('vct' if m>=45 else 'cb',m,4.6,1.,.25,.8),3.05,g)
mu.add(note('tb',38,2.6,1.,.5,1.2),5.10,.26); mu.add(note('hn',53,2.2,1.,.6,1.2,p=.3),5.3,.10)
# isimler: cello agidi  re - do# - sib - la
for m,t,d,g in ((62,7.95,.85,.34),(61,8.78,.48,.30),(58,9.22,.62,.32),(57,9.80,1.15,.36)): mu.add(verb(note('vc',m,d,1.,.10,.35,start=.12),2.6,.5,3800),t,g)
pad((38,50,57),7.9,2.7,.12,('cb','vc','va'),.9,.6)
# uzay
mu.add(note('cb',38,3.0,1.,.8,.35),10.9,.20); mu.add(note('vnt',74,2.6,1.,1.2,.3,p=.4),11.2,.050); mu.add(note('vnt',75,1.6,1.,1.0,.25,p=-.4),12.3,.045)
# harita: ostinato
b=60/104/2; k=0; t=14.60
while t<21.25:
    u=(t-14.6)/6.65; m=(38,38,50,38,39,38,50,41)[k%8] if t<18.8 else (38,50,38,51,38,50,42,51)[k%8]; mu.add(note('sp',m,.22,1.,.003,.12),t,(.16+.24*u)*(1.25 if k%4==0 else .85)); 
    if k%4==0: mu.add(drum('BDrumNewhit_v5_rr1_Sum',.72),t,.20+.26*u)
    if u>.45 and k%8 in (3,6,7): mu.add(drum('BDrumNewhit_v4_rr2_Sum',.95),t,.10+.20*u)
    t+=b; k+=1
for m,t0,d,g in ((38,16.8,2.4,.20),(41,18.0,1.6,.18),(45,19.0,2.2,.22),(50,19.9,1.4,.20)): mu.add(note('tb' if m<48 else 'hn',m,d,1.,.7,.25),t0,g)
for m,t0 in ((62,17.4),(63,18.5),(66,19.5),(69,20.3)): mu.add(note('vat',m,1.3,1.,.5,.3,p=.35),t0,.10)
# baslik
mu.add(braam(38,4.6,1.,1.15),21.58,.50); mu.add(braam(26,4.6,1.,.6),21.58,.36)
mu.add(timp(1,3 if not os.path.exists(V+'Percussion/Timpani/Timpani1_Hit_v4_rr1_Sum.wav') else 4,1.,.92),21.58,.5)
# 1915: yaylilar + solo keman (hicaz: la sib do# re)
pad((50,57,62),24.5,1.95,.15,('vc','va','va'),.6,.9); pad((46,58,62,65),26.3,1.8,.15,('vc','va','va','vn'),.6,.8)
for m,t,d,g in ((74,24.75,.75,.15),(73,25.45,.42,.13),(70,25.85,.55,.14),(69,26.4,.80,.15),(70,27.15,.35,.13),(69,27.48,.55,.13)): mu.add(verb(note('vn',m,d,1.,.09,.32,start=.10,p=-.15),3.,.55,4200),t,g)
# bugun: korno yukselis
for m,t,d,g in ((38,28.1,2.1,.36),(45,28.1,2.1,.22),(50,28.5,1.7,.22),(57,29.05,1.2,.22),(62,29.65,.75,.18)): mu.add(verb(note('tb' if m<44 else 'hn',m,d,1.,.12,.6,p=(-.3 if m%2 else .3)),2.8,.35,3000),t,g)
for i,t in enumerate((28.55,28.85,29.15,29.45,29.6,29.75,29.9)): mu.add(drum('BDrumNewhit_v6_rr%d_Sum'%(1+i%2),.80),t,.22+.05*i)
# yeralti
mu.add(note('cb',38,7.8,1.,1.5,.6),30.5,.22); mu.add(note('cb',39,2.6,1.,1.2,.8),33.4,.10); mu.add(note('vnp',86,3.8,1.,1.6,.5,p=.4),34.3,.045); mu.add(note('vct',50,2.6,1.,1.6,.12),35.8,.16); mu.add(note('vat',57,2.3,1.,1.5,.10,p=.3),36.1,.13); mu.add(note('vnt',62,1.9,1.,1.4,.10,p=-.3),36.5,.10)
# secim nabzi
b=60/92/2; k=0; t=38.42
while t<47.9:
    B_=t>=42.55; m=((38,38,41,38,44,38,43,41) if not B_ else (34,34,41,34,46,34,45,41))[k%8]; u=(t-38.4)/9.5; mu.add(note('sp',max(36,m) if m>=36 else 46,.26,1.,.003,.14),t,.20+.10*u); 
    if k%4==0: mu.add(drum('BDrumNewhit_v5_rr2_Sum',.68),t,.30+.12*u)
    if k%8==6: mu.add(drum('BDrumNewhit_v4_rr1_Sum',1.0),t,.16+.10*u)
    t+=b; k+=1
pad((38,50,53,57),38.45,3.6,.13,('cb','vc','va','va'),.5,.7); pad((46,53,58,62),42.65,2.6,.15,('vc','vc','va','vn'),.5,.8); pad((45,52,57,61),45.3,2.5,.16,('vc','vc','va','vn'),.6,.35)
mu.add(note('hn',50,1.8,1.,.4,.7,p=.2),42.9,.13); mu.add(note('hn',57,2.2,1.,.5,.6,p=-.2),45.2,.13)
# kurallar: davul duvari
b=60/132/2; k=0; t=48.05
while t<54.35:
    u=(t-48.05)/6.3; ac=k%8 in (0,3,6); mu.add(drum('BDrumNewhit_v%d_rr%d_Sum'%(6 if ac else 4,1+k%2),.70 if ac else .92),t,(.40 if ac else .17)*(1+.55*u)); mu.add(note('sp',(38,38,50,38,38,51,38,50)[k%8],.18,1.,.003,.10),t,.22+.16*u); t+=b; k+=1
for m,t0 in ((38,48.05),(41,50.27),(43,52.47)): mu.add(braam(m,2.1,1.,.75),t0,.30)
for i,(m,t0) in enumerate(((62,48.1),(65,50.3),(67,52.5),(69,53.4))): mu.add(note('vnt',m,2.0 if i<2 else .95,1.,.4,.08,p=.3),t0,.10+.02*i)
# radar + hayalet
mu.add(note('cb',38,5.4,1.,.8,.05),55.0,.24); mu.add(note('vnp',87,3.2,1.,1.6,.4,p=.4),55.7,.040); mu.add(note('vnp',86,3.0,1.,1.6,.4,p=-.4),56.1,.036)
for m,t0,g in ((50,58.3,.15),(51,58.6,.13),(57,59.0,.13),(63,59.4,.12),(68,59.8,.11)): mu.add(note('vct' if m<55 else 'vat',m,60.52-t0-.03,1.,.7,.03,p=(m%3-1)*.4),t0,g)
# anne: tek nota
mu.add(note('vnp',81,2.2,1.,1.3,.02,p=.2),62.05,.070); mu.add(note('cb',38,2.2,1.,1.2,.02),62.05,.15)
mu.x[int(60.54*SR):int(62.0*SR)]=0; 
mu.add(braam(38,2.8,1.,.5),64.47,.34)
# ================= MIKS
def hall(x,sec,wet,dark): return np.stack([fftconvolve(x[:,c],ir(sec,dark,.03,11)[:,c])[:len(x)] for c in (0,1)],1)*wet
M=mu.x+hall(mu.x,2.8,.20,4200)
M[int(60.545*SR):int(62.0*SR)]*=0; cut=int(64.31*SR); e_=int(64.45*SR)
from scipy.signal import lfilter
def duck(x,s,lo,md,hi):
    a=lp(x,260,2); c=hp(x,5200,2); b=x-a-c; return a*db(-lo*s)[:,None]+b*db(-md*s)[:,None]+c*db(-hi*s)[:,None]
e=np.abs(dry).max(1); a=np.exp(-1/(.16*SR)); s=np.maximum(lfilter([1-a],[1,-a],e),0); s=np.clip(s/.085,0,1); s=np.maximum(s,np.concatenate([s[int(.05*SR):],np.zeros(int(.05*SR))]))
F=fx.x; dm=db(-6.8*s)[:,None]; df=db(-5.6*s)[:,None]
MD=duck(M,s,3.5,9.5,7.)*.92; FD=duck(F,s,4.5,11.5,9.)*.70; mix=vo.x*1.42+MD+FD
mix[cut:e_]*=0; f_=int(.012*SR); mix[cut-f_:cut]*=np.linspace(1,0,f_)[:,None]
n=int(END*SR); mix=mix[:n]; q=int(.5*SR); mix[-q:]*=np.linspace(1,0,q)[:,None]**1.2; mix=hp(mix,33,3); mix=mix+bp(mix,95,210)*.16
import pyloudnorm as pl
mt=pl.Meter(SR); L=mt.integrated_loudness(mix); mix*=db(-13.2-L)
# sinirlayici (ileri bakisli)
def limit(x,c=db(-1.4),la=.004,rel=.09):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    up_=resample_poly(x,4,1,axis=0); pk=np.abs(up_).max(1); pk=pk[:len(pk)//4*4].reshape(-1,4).max(1); pk=np.concatenate([pk,np.zeros(len(x)-len(pk))]); g=np.minimum(1,c/(pk+1e-9)); w=int(la*SR); g=-maximum_filter1d(-g,2*w+1); g=uniform_filter1d(g,w); a=np.exp(-1/(rel*SR)); o=np.empty_like(g); y=1.
    gl=g.tolist(); out=[]
    for v in gl: y=v if v<y else v+(y-v)*a; out.append(y)
    return x*np.array(out)[:,None]
mix=limit(mix); sf.write(A+('mix_yt.wav' if YT else 'mix.wav'),mix.astype(np.float32),SR,subtype='PCM_24')
for nm,x in (('vo',vo.x*1.42),('mu',MD),('fx',FD)): sf.write(A+f'stem_{nm}{"_yt" if YT else ""}.wav',(x[:n]*db(-13.2-L)).astype(np.float32),SR)
print('LUFS',round(mt.integrated_loudness(mix),2),'tepe',round(20*np.log10(np.abs(resample_poly(mix,4,1,axis=0)).max()),2),'sure',len(mix)/SR)
