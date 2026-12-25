import sys,ast; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b2']
from snd import *; from tl2 import VO,END,CUT,VUR,SIYAH,at
from scipy.signal import lfilter
A='/home/claude/ww3/audio/'; Q='/home/claude/ww3/b2/'; T=END+1.5; C=dict(CUT)
_t=ast.parse(open('/home/claude/ww3/engine/score.py').read())   # efekt islevleri 1. bolumden (yalniz tanimlar)
def _f(b):
    for x in b:
        if isinstance(x,ast.FunctionDef): yield x
exec(compile(ast.Module(body=list(_f(_t.body)),type_ignores=[]),'score','exec'))
vo,fx,mu=Mix(T),Mix(T),Mix(T)
src={k:dec(Q+f'assets/{k}.mp3') for k in ('anlatici','abd','rus','ogul_tel','anne')}; src['kapidaki']=dec(A+'ogul.mp3')
_ph=phone
def phone(x,g=1.):
    n=len(x)
    while int(n/SR*SR)!=n: n-=1
    return _ph(x[:n],g)
def esit(y,h=.115):   # konusulan kisimlarin ortalama duzeyi esitlenir
    m=np.abs(y).max(1); a=np.exp(-1/(.05*SR)); s=lfilter([1-a],[1,-a],m); r=np.sqrt((y[s>s.max()*.18]**2).mean()); return y*h/r
def hat(x):     # lider: odada, ama telefon hattindan da duyulur
    y=anl(x); p=phone(x,.6); n=min(len(y),len(p)); return bp(y,130,7600)[:n]*.62+p[:n]*.55
def kapiardi(x): # kalin kapinin arkasi + merdiven boslugu
    y=anl(x); m=lp(y,1050,2)+bp(y,1700,2900)*.20; m=m+bp(m,170,320)*.7; m=np.concatenate([m,np.zeros((int(.9*SR),2))]); return lp(verb(m,1.9,.42,1500,.03,17),2600,1)
ISL=dict(anlatici=anl,abd=hat,rus=hat,ogul_tel=lambda x: phone(x,.62),anne=anl,kapidaki=kapiardi)
SEV=dict(anlatici=.126,abd=.112,rus=.112,ogul_tel=.108,anne=.128,kapidaki=.092)
EKD={0:3.0,2:1.,14:-1.}   # satir bazinda dB
for i_,(k,a,b,t) in enumerate(VO): vo.add(esit(ISL[k](seg(k,a,b,.004,.04)),SEV[k])*db(EKD.get(i_,0.)),t)
dry=vo.x.copy(); w=np.stack([fftconvolve(dry[:,c],ir(1.3,3600,.028,7)[:,c])[:len(dry)] for c in (0,1)],1); vo.x=dry+hp(w,220)*.030
# ================= EFEKTLER
def ek(x,t,g=1.): fx.add(x,t,g)
def vurus(g=1.,seed=1,sert=1.):   # yumrukla ahsap kapi
    r=np.random.default_rng(seed); t=tt(.6); y=sum(a*np.sin(2*np.pi*f*r.uniform(.98,1.02)*t+r.uniform(0,3))*np.exp(-t*d) for f,d,a in ((74,17,1.),(128,23,.85),(203,31,.55),(331,44,.30),(540,66,.16))); y=y+lp(noise(.6,1)[:,0],520)*np.exp(-t*42)*2.1*sert+bp(noise(.6,1)[:,0],900,3600)*np.exp(-t*130)*.75*sert; return verb(st(sat(y*.8,1.9)),1.7,.34,2300,.018,23)*g
def zil_abd(sec,g):   # masa telefonu: iki ton
    t=tt(sec); q=(t*17)%1<.5; y=np.where(q,np.sin(2*np.pi*1020*t),np.sin(2*np.pi*1290*t)); y=y+.3*np.sign(y); return verb(env(st(bp(y,500,4200)),.006,.03),1.1,.28,4200)*g
def zil_rus(sec,g):   # kirmizi hat: mekanik cingirak
    t=tt(sec+.5); o=np.zeros(len(t))
    for i in range(int(sec*25)):
        p=int(i/25*SR); L=min(len(t)-p,int(.45*SR)); q=t[:L]; f=1730 if i%2 else 2120; o[p:p+L]+=(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*2.41*q)+.25*np.sin(2*np.pi*f*3.7*q))*np.exp(-q*11)*(.8+.2*np.sin(i*1.7))
    return verb(st(bp(o,900,9000)),1.2,.30,5000)*g*.30
def kilit(g=1.,seed=5):  # kol / dil takirtisi
    r=np.random.default_rng(seed); t=tt(.28); y=sum(np.sin(2*np.pi*f*r.uniform(.97,1.03)*t)*np.exp(-t*d)*a for f,d,a in ((412,34,1.),(987,48,.7),(1830,70,.45),(3270,95,.30)))+bp(noise(.28,1)[:,0],1200,7000)*np.exp(-t*120)*1.4+np.sin(2*np.pi*96*t)*np.exp(-t*30)*1.1; return verb(st(y*.5),1.2,.25,3600,.012,29)*g
def gicir(sec,g): t=tt(sec); f=310+190*(t/sec)+18*np.sin(2*np.pi*9*t); y=np.sin(2*np.pi*np.cumsum(f)/SR+2.4*np.sin(2*np.pi*np.cumsum(f*2.02)/SR)); y=y*(.55+.45*np.sign(np.sin(2*np.pi*31*t))*.6); return verb(env(st(bp(y,380,4200)),.05,.12),1.,.3,3600)*g
def cizirti(sec,g): t=tt(sec); y=noise(sec)*np.sign(np.sin(2*np.pi*(90+500*(t/sec))*t))[:,None]; y=bp(y,700,9000)+.5*st(np.sign(np.sin(2*np.pi*1400*t*(1+.3*np.sign(np.sin(2*np.pi*37*t)))))); return env(y,.002,.03)*g
# --- 1 hayalet gemi
ek(horn_ship(1.9,46,.46),0.); ek(boom(4.2,62,25),0.,.80); ek(env(sea(2.0,21,700),.01,.2),0.,.24); ek(creak(1.5,.08),.35); ek(env(riser(.42,.22,240,4200),0,.004),1.33)
# --- 2 rihtim: sayim
ek(tick(.55,1300),1.75); ek(boom(2.,70,36),1.75,.40); ek(env(rainb(2.3),.02,.05),1.75,.27); hum=lambda s,g: env(st(np.sin(2*np.pi*50*tt(s))*.6+np.sin(2*np.pi*100.3*tt(s))*.35+np.sin(2*np.pi*150*tt(s))*.12)+bp(noise(s),2500,7000)*.05,.02,.04)*g
ek(hum(2.25,.060),1.75)
for i in range(23): ek(tick(.15+.006*i,1900+38*i),1.80+i*.62/23)
ek(boom(3.4,84,27),2.46,1.0); ek(ping(740,.36),2.46); ek(gong('gong_hit_f',.52),2.46,.16); ek(heartb(.62),3.25); ek(whoosh(.5,300,2800,.26),3.62)
# --- 3 yanan gemi
ek(expl(3.2,.62),4.0); ek(boom(4.,66,25),4.0,.95); ek(env(sea(2.6,2,1300),.02,.2),4.0,.40); ek(env(lp(noise(2.6),240)*1.6+crackle(2.6,36)*.9,.02,.2),4.0,.46); ek(expl(2.4,.62),5.92); ek(boom(2.6,70,26),5.92,.70); ek(env(riser(.95,.34,180,4400),0,.004),5.55)
# --- 4 iki telefon
ek(boom(2.4,72,34),6.5,.55); ek(zil_abd(.62,.23),6.50); ek(hum(4.7,.040),6.5); ek(whoosh(.42,260,3000,.34),7.68); ek(boom(2.6,66,30),7.98,.62); ek(zil_rus(.62,.62),7.90)
ek(tick(.5,900),8.98); ek(boom(2.,60,32),9.04,.42); ek(tick(.5,900),9.93); ek(boom(2.2,60,29),9.97,.50); ek(env(riser(.62,.30,240,4800),0,.004),10.63)
# --- 5 yakinlasma: uc basamak
for i,(a_,f) in enumerate(((11.25,1100),(11.87,1390),(12.49,1750))): ek(cizirti(.13,.11+.02*i),a_); ek(boom(1.9,72+8*i,34),a_,.50+.10*i); ek(ping(f,.17+.03*i),a_+.02)
ek(env(rainb(2.3),.02,.05),11.25,.20); ek(hum(5.2,.055),11.25); ek(env(riser(.9,.36,180,4600),0,.004),12.6)
# --- 6 kayip
ek(boom(2.4,60,30),13.5,.55); ek(env(rainb(3.0),.05,.10),13.5,.24); ek(heartb(.62),13.75); ek(heartb(.62),14.5); ek(cizirti(.34,.34),14.86); ek(powerdown(1.3,.52),15.04); ek(boom(2.6,56,24),15.05,.85)
for i in range(3): ek(ping(1050,.20-.03*i),15.10+i*.4)
# --- 7 kapi: her sey susar, sonra uc vurus
z0,z1=int(16.40*SR),int(16.52*SR); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0
ek(env(lp(rainb(3.4),1500)+lp(noise(3.4),130)*.5,.05,.05),16.5,.30)
for i,(v,g) in enumerate(zip(VUR,(.98,1.02,1.30))): ek(vurus(g,3+i),v)
for i in range(3): ek(verb(tick(.10,1500 if i%2 else 1150),1.2,.3,3000),17.75+i*.75)
# --- 8 telefon titrer
z0,z1=int(19.72*SR),int(19.75*SR); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0
ek(buzz(.60,.44),19.76); ek(buzz(.18,.44),20.54); ek(tick(.35,1700),20.74); ek(env(lp(rainb(3.2),2400),.05,.05),19.75,.24); ek(env(bp(noise(3.0),500,3000),.02,.02),20.75,.014)
for a_,g in ((21.75,.55),(22.5,.62),(23.25,.72)): ek(heartb(g),a_)
ek(env(riser(1.15,.46,220,5200),0,.004),22.58)
# --- 9 kapi gozu
z0,z1=int(23.70*SR),int(23.74*SR); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0
ek(kilit(.34,8),23.74); ek(boom(3.6,58,24),23.86,.95); ek(gong('gong_hit_ff',.42),23.88,.22); ek(env(lp(noise(3.),180)*2.,.3,.05),23.8,.17)
for i in range(7): t_=tt(.12); ek(verb(st(np.sin(2*np.pi*np.cumsum(900+700*np.exp(-t_*60)+i*37)/SR)*np.exp(-t_*42)),1.8,.6,4000),24.15+i*.37,.055)
ek(lamp(.55),25.40); ek(env(st(np.sin(2*np.pi*1760*tt(.4))*.4+np.sin(2*np.pi*2637*tt(.4))*.25),.02,.2),25.50,.05); ek(lamp(.5),25.84); ek(boom(3.,80,26),25.88,1.05); ek(expl(1.2,.24),25.88)
# --- 10 karar
ek(boom(2.6,68,28),26.75,.62); ek(env(lp(rainb(3.6),1500)+lp(noise(3.6),130)*.5,.05,.05),26.75,.24)
for a_ in (27.25,28.25,29.25,30.25): ek(tick(.50,2400),a_); ek(np.pad(st(np.sin(2*np.pi*1180*tt(.07))*np.exp(-tt(.07)*60)),((0,int(.01*SR)),(0,0))),a_,.15); ek(tick(.24,1800),a_-.5)
for a_ in (27.0,27.75,28.5,29.2,29.8): ek(heartb(.66),a_)
ek(pop(.24),27.37); ek(whoosh(.26,300,2600,.18),27.24); ek(pop(.24),27.61); ek(whoosh(.26,300,2600,.18),27.48); ek(env(riser(1.0,.40,200,4800),0,.004),29.25)
# --- 11 kol: muzik yok, yalniz metal
z0,z1=int(30.24*SR),int(30.27*SR); s_=tick(.50,2400); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0; ek(s_,30.27); ek(env(lp(noise(1.),130)*.6+lp(rainb(1.),1200),.02,.02),30.27,.24)
ek(gicir(.60,.13),30.37); ek(kilit(.72,11),30.99); ek(vurus(.42,31,.6),30.99); ek(kilit(.55,12),31.13); ek(vurus(.34,32,.6),31.13)
z0,z1=int(31.24*SR),int(31.26*SR); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0
ek(vurus(1.55,9),31.31); ek(boom(2.2,58,26),31.31,.55)
# ================= MUZIK (Re minor / hicaz)
lerp_=lambda a,b,u: a+(b-a)*u
def nabiz(t0,t1,pat,g0,g1,dr=(.24,.40),kk=0,adim=.25):
    k=kk; t=t0
    while t<t1-.02:
        u=(t-t0)/(t1-t0); m=pat[k%8]; mu.add(note('sp',m if m>=36 else 46,.20,1.,.003,.12),t,lerp_(g0,g1,u)*(1.22 if k%4==0 else .88))
        if k%2==0: mu.add(drum('BDrumNewhit_v5_rr%d_Sum'%(1+(k//2)%2),.70),t,lerp_(*dr,u)*(1. if k%4==0 else .62))
        if k%8 in (3,7): mu.add(drum('BDrumNewhit_v4_rr1_Sum',.98),t,lerp_(*dr,u)*.42)
        t+=adim; k+=1
mu.add(braam(26,3.2,1.,.5),0.,.30); mu.add(note('cb',38,3.6,1.,.25,.4),0.,.24); mu.add(note('vnt',74,1.6,1.,.7,.1,p=.4),.15,.040); mu.add(note('vnt',75,1.2,1.,.6,.06,p=-.4),.55,.040)
mu.add(braam(38,1.6,1.,1.),2.46,.34); mu.add(note('vct',50,1.4,1.,.2,.1),2.5,.16); mu.add(note('vat',56,1.4,1.,.4,.1,p=.3),2.5,.11)
for m,g in ((38,.38),(45,.20),(50,.18)): mu.add(note('vct' if m>=45 else 'cb',m,2.4,1.,.12,.12),4.0,g)
mu.add(note('tb',38,2.0,1.,.3,.3),4.05,.24); mu.add(note('hn',53,1.4,1.,.5,.2,p=.3),5.0,.12); mu.add(timp(1,3,1.,.92),4.0,.34)
nabiz(6.5,11.25,(38,38,50,38,39,38,50,41),.16,.30,(.16,.42)); pad((38,50,57),6.6,2.4,.10,('cb','vc','va'),.5,.4); pad((38,51,58),9.0,2.2,.12,('cb','vc','va'),.35,.1)
for t0,m in ((9.05,50),(9.98,51)): mu.add(note('hn',m,.8,1.,.03,.3,p=.2 if m==50 else -.2),t0-.02,.15); mu.add(note('tb',m-12,.8,1.,.03,.3),t0-.02,.18)
nabiz(11.25,13.5,(38,45,50,45,51,45,50,57),.28,.44,(.40,.66)); pad((38,50,57,63),11.25,2.25,.14,('cb','vc','va','vn'),.2,.05); mu.add(note('vnt',81,1.9,1.,1.2,.05,p=.3),11.5,.09); mu.add(note('hn',50,1.1,1.,.6,.05,p=-.2),12.35,.15); mu.add(note('tb',38,1.1,1.,.6,.05),12.35,.20)
mu.add(note('cb',38,1.5,1.,.3,.05),13.5,.20); mu.add(note('vnp',86,1.5,1.,.5,.03,p=.4),13.5,.050); mu.add(note('vnp',87,1.2,1.,.6,.03,p=-.4),13.85,.045)
mu.add(braam(26,1.6,1.,.45),15.05,.34); mu.add(note('cb',26 if 26 in B['cb'] else 38,1.3,1.,.1,.2),15.05,.16)
z0,z1=int(16.38*SR),int(16.50*SR); mu.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; mu.x[z1:]=0
mu.add(note('cb',38,2.0,1.,1.,.10),17.6,.10); mu.add(note('vnp',81,1.8,1.,1.,.08,p=.2),17.9,.030)
mu.add(note('cb',38,2.9,1.,.7,.03),20.8,.17); mu.add(note('vnp',81,2.8,1.,1.1,.03,p=.2),20.9,.060); mu.add(note('vnp',82,1.8,1.,1.,.03,p=-.3),21.9,.062)
for m,t0,g in ((50,22.0,.10),(56,22.5,.11),(63,22.9,.12),(68,23.2,.12)): mu.add(note('vct' if m<55 else 'vat',m,23.72-t0,1.,.5,.02,p=(m%3-1)*.4),t0,g)
z0,z1=int(23.71*SR),int(23.74*SR); mu.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; mu.x[z1:]=0
mu.add(braam(26,2.6,1.,.55),23.88,.40)
for i,m in enumerate((62,63,68,69,74)): mu.add(note('vat' if m<66 else 'vnt',m,.30,1.,.02,.9,p=(-.5,.4,-.2,.5,0)[i]),23.88,.088)
mu.add(note('cb',38,1.5,1.,.1,.2),24.1,.16)
z0,z1=int(25.47*SR),int(25.50*SR); mu.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; mu.x[z1:]=0
mu.add(note('vnp',86,.36,1.,.05,.03,p=.2),25.50,.05); mu.add(note('vnp',78,.36,1.,.05,.03,p=-.2),25.50,.05)
mu.add(braam(27,1.3,1.,.8),25.88,.40)
for i,m in enumerate((62,63,68,69,75,80)): mu.add(note('vat' if m<66 else 'vnt',m,.72,1.,.008,.14,p=(-.5,.4,-.2,.5,0,.3)[i]),25.88,.115)
nabiz(26.75,30.2,(38,38,50,38,39,38,50,41),.16,.34,(.24,.52)); pad((38,50,56),26.8,3.35,.12,('cb','vc','va'),.5,.03); mu.add(note('vnt',80,1.9,1.,1.3,.02,p=.3),28.3,.085); mu.add(note('hn',50,.9,1.,.6,.02,p=-.2),29.3,.14); mu.add(note('tb',38,.9,1.,.6,.02),29.3,.19)
z0,z1=int(30.24*SR),int(30.27*SR); mu.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; mu.x[z1:]=0
# ================= MIKS
wet=hall(mu.x,2.6,.20,4200)
for a_,b_ in ((16.46,17.6),(30.27,END+1.)): wet[int(a_*SR):int(b_*SR)]*=.12
M=mu.x+wet; e=np.abs(dry).max(1); a=np.exp(-1/(.16*SR)); s=np.maximum(lfilter([1-a],[1,-a],e),0); s=np.clip(s/.055,0,1); s=np.maximum(s,np.concatenate([s[int(.05*SR):],np.zeros(int(.05*SR))]))
MD=duck(M,s,4.,11.5,8.)*.92; FD=duck(fx.x,s,5.,12.5,10.)*.72; mix=vo.x*1.42+MD+FD
n=int(END*SR); mix=mix[:n]; q=int(.10*SR); mix[-q:]*=np.linspace(1,0,q)[:,None]**1.1; mix=hp(mix,33,3); mix=mix+bp(mix,95,210)*.16
import pyloudnorm as pl
mt=pl.Meter(SR); g=-13.2-mt.integrated_loudness(mix); mix=limit(mix*db(g),db(-2.3)); sf.write(Q+'ses.wav',mix.astype(np.float32),SR,subtype='PCM_24')
for nm,x in (('vo',vo.x*1.42),('mu',MD),('fx',FD)): sf.write(Q+f'stem_{nm}.wav',(x[:n]*db(g)).astype(np.float32),SR)
print('LUFS',round(mt.integrated_loudness(mix),2),'tepe',round(20*np.log10(np.abs(resample_poly(mix,4,1,axis=0)).max()),2),'sure',len(mix)/SR)
