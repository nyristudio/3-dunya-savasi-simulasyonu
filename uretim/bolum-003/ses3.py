import sys,ast; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b3']
from snd import *; from tl3 import VO,END,CUT,SIYAH,KARAR,BITIS,KES,KAY,at
from scipy.signal import lfilter
Q='/home/claude/ww3/b3/'; T=END+1.5; C=dict(CUT)
def _al(p,ad=None): return [x for x in ast.parse(open(p).read()).body if isinstance(x,ast.FunctionDef) and (ad is None or x.name in ad)]
exec(compile(ast.Module(body=_al('/home/claude/ww3/engine/score.py'),type_ignores=[]),'score','exec')); _ph=phone
exec(compile(ast.Module(body=_al('/home/claude/ww3/b2/ses2.py',{'phone','esit','hat','vurus','zil_abd','zil_rus','kilit','cizirti'}),type_ignores=[]),'ses2','exec'))
vo,fx,mu=Mix(T),Mix(T),Mix(T); src={k:dec(p) for k,p in KAY.items()}
ISL=dict(soru=anl,vo2=anl,vo3=anl,abd=hat,rus=hat,anne=anl,adam=lambda x: anl(x)+bp(anl(x),110,240)*.30,tel=lambda x: phone(x,.70))
SEV=dict(soru=.128,vo2=.124,vo3=.124,abd=.114,rus=.114,anne=.122,adam=.118,tel=.116); EKD={0:.5,1:-.5,2:-.5,5:3.5,6:2.5,8:1.,9:1.,10:2.,11:2.5}
for i_,(k,a,b,t) in enumerate(VO): vo.add(esit(ISL[k](seg(k,a,b,.004,.04)),SEV[k])*db(EKD.get(i_,0.)),t)
dry=vo.x.copy(); w=np.stack([fftconvolve(dry[:,c],ir(1.3,3600,.028,7)[:,c])[:len(dry)] for c in (0,1)],1); vo.x=dry+hp(w,220)*.030
def ek(x,t,g=1.): fx.add(x,t,g)
def kes(X,a,b=.03,to=None):   # a aninda sus
    z0,z1=int(a*SR),int((a+b)*SR); X.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; X.x[z1:(int(to*SR) if to else None)]=0
hum=lambda s,g: env(st(np.sin(2*np.pi*50*tt(s))*.6+np.sin(2*np.pi*100.3*tt(s))*.35+np.sin(2*np.pi*150*tt(s))*.12)+bp(noise(s),2500,7000)*.05,.02,.04)*g
def kagit(sec,g,sd=1):   # kagit surtunmesi
    t=tt(sec); y=bp(noise(sec),1800,9500); e=np.abs(np.interp(t,np.linspace(0,sec,14),np.random.default_rng(sd).random(14)))**1.5; return env(y*e[:,None],.02,.05)*g
def can(f,g,d=2.2): t=tt(3.); return verb(st(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d*q) for r,a,q in ((1,1.,1.),(2.76,.42,1.7),(5.4,.20,2.6),(8.9,.08,3.8)))),2.6,.42,5200)*g
# --- 1 uc serit
ek(boom(3.4,74,26),0.,1.0); ek(tick(.6,1500),0.); ek(env(riser(.34,.16,260,4200),0,.004),.42); ek(boom(2.4,70,31),at(0,.76)-.02,.62); ek(whoosh(.32,300,2600,.20),at(0,.76)-.20); ek(boom(2.6,62,28),at(0,2.03)-.02,.70); ek(whoosh(.32,240,2200,.22),at(0,2.03)-.20)
# --- 2 iki lider
ek(whoosh(.46,240,3200,.42),2.56); ek(boom(2.4,66,30),2.80,.55); ek(hum(2.5,.045),2.75); ek(zil_abd(.20,.13),2.70); ek(tick(.5,900),2.90); ek(tick(.5,900),3.90); ek(boom(2.2,60,29),3.93,.46); ek(env(riser(.80,.36,220,4800),0,.004),4.43)
# --- 3 annenin kapisi: her sey susar
kes(fx,5.22); ek(boom(2.6,58,26),5.25,.55); ek(env(lp(rainb(3.6),1700)+lp(noise(3.6),130)*.5,.04,.10),5.25,.30)
for i in range(4): ek(verb(tick(.10,1500 if i%2 else 1150),1.2,.3,3000),5.40+i*.90)
ek(heartb(.60),6.40); ek(heartb(.62),7.15); ek(heartb(.60),7.78); ek(boom(2.8,62,27),8.44,.55)
# --- 4 iki yarim
ek(env(lp(rainb(2.6),1500),.05,.3),8.75,.16); ek(kagit(.34,.30,2),8.74); ek(kagit(.60,.42,5),KES-.62); ek(env(riser(.60,.34,240,5200),0,.004),KES-.60); ek(boom(3.4,80,27),KES,1.0); ek(vurus(.34,9,.7),KES); ek(can(587.3,.085),KES); ek(can(698.5,.050),KES+.25); ek(can(880.,.040),KES+.50)
# --- 5 ayni yuz
kes(fx,11.22); ek(boom(3.2,86,28),11.25,1.0); ek(cizirti(.12,.14),11.25); ek(gong('gong_hit_ff',.42),11.25,.18); kes(fx,11.95,.04)
# --- 6 telefon
ek(buzz(.62,.52),12.0); ek(tick(.35,1700),11.98); ek(env(lp(rainb(3.2),2000),.04,.05),12.0,.20); ek(buzz(.62,.20),13.10); ek(buzz(.62,.16),14.15)
# --- 7 uyari
ek(boom(2.4,60,27),13.0,.50)
for a_,g in ((13.30,.60),(13.95,.64),(14.55,.70)): ek(heartb(g),a_)
ek(boom(2.2,64,28),14.0,.42); ek(env(riser(.95,.46,200,5000),0,.004),14.28)
# --- 8 vermezsen
kes(fx,15.22); ek(boom(4.,84,25),15.25,1.0); ek(expl(2.2,.34),15.25); ek(horn_ship(1.5,58,.34),15.25); ek(env(sea(3.1,5,1100),.02,.1),15.25,.30); ek(siren(2.6,.10),15.4); ek(boom(4.,72,24),16.75,1.0); ek(gong('gong_hit_f',.50),16.75,.18); ek(horn_ship(1.4,44,.44),16.75); ek(env(riser(.80,.42,200,4800),0,.004),17.43)
# --- 9 karar
kes(fx,18.22); ek(boom(2.8,70,28),18.25,.78); ek(hum(4.5,.040),18.25)
for i in range(5): ek(tick(.52,2400),BITIS-5+i+.0) if BITIS-5+i>18.2 else None; ek(np.pad(st(np.sin(2*np.pi*1180*tt(.07))*np.exp(-tt(.07)*60)),((0,int(.01*SR)),(0,0))),max(18.26,BITIS-5+i),.13); ek(tick(.24,1800),max(18.3,BITIS-5+i+.5))
for a_ in (18.75,19.5,20.25,21.0,21.65,22.2): ek(heartb(.62),a_)
ek(pop(.24),18.80); ek(whoosh(.26,300,2600,.18),18.66); ek(pop(.24),19.05); ek(whoosh(.26,300,2600,.18),18.92); ek(env(riser(1.1,.46,200,5000),0,.004),21.62)
# --- 10 telefonu kimse acmadi
kes(fx,22.72); ek(kilit(.26,8),22.76); ek(np.pad(st(np.sin(2*np.pi*880*tt(.10))*np.exp(-tt(.10)*22)),((0,int(.01*SR)),(0,0))),22.80,.16); ek(env(bp(noise(2.2),500,3000)+st(np.sin(2*np.pi*100*tt(2.2)))*.5,.02,.01),22.78,.022); ek(env(lp(rainb(2.2),1300),.04,.02),22.75,.12); ek(heartb(.60),23.55); ek(heartb(.70),24.25)
kes(fx,SIYAH-.02,.02); ek(boom(2.2,66,24),SIYAH,1.05); ek(kilit(.40,12),SIYAH)
# ================= MUZIK (Re minor / hicaz)
lerp_=lambda a,b,u: a+(b-a)*u
def nabiz(t0,t1,pat,g0,g1,dr=(.24,.40),kk=0,adim=.25):
    k=kk; t=t0
    while t<t1-.02:
        u=(t-t0)/(t1-t0); m=pat[k%8]; mu.add(note('sp',m if m>=36 else 46,.20,1.,.003,.12),t,lerp_(g0,g1,u)*(1.22 if k%4==0 else .88))
        if k%2==0: mu.add(drum('BDrumNewhit_v5_rr%d_Sum'%(1+(k//2)%2),.70),t,lerp_(*dr,u)*(1. if k%4==0 else .62))
        if k%8 in (3,7): mu.add(drum('BDrumNewhit_v4_rr1_Sum',.98),t,lerp_(*dr,u)*.42)
        t+=adim; k+=1
P1=(38,38,50,38,39,38,50,41); P2=(38,45,50,45,51,45,50,57)
mu.add(braam(26,2.4,1.,.7),0.,.36); mu.add(note('cb',38,2.7,1.,.05,.3),0.,.26); nabiz(0.,2.75,P1,.20,.30,(.24,.42)); mu.add(note('hn',50,.7,1.,.03,.3,p=.25),at(0,.76),.17); mu.add(note('tb',38,.7,1.,.03,.3,p=-.25),at(0,2.03),.24); mu.add(note('hn',51,.6,1.,.03,.2,p=-.2),at(0,2.03),.13)
nabiz(2.75,5.20,P1,.18,.36,(.20,.50)); pad((38,51,58),2.8,2.4,.12,('cb','vc','va'),.4,.05); mu.add(note('hn',50,.8,1.,.03,.3,p=.2),2.9,.12); mu.add(note('hn',51,.8,1.,.03,.3,p=-.2),3.93,.12); mu.add(note('tb',38,1.0,1.,.4,.05),4.2,.18); mu.add(note('vnt',81,.9,1.,.7,.03,p=.3),4.3,.08)
kes(mu,5.20,.04)
mu.add(note('cb',38,3.4,1.,1.0,.4),5.35,.13); mu.add(note('vnp',81,2.6,1.,1.2,.3,p=.2),5.7,.036); mu.add(note('vnp',82,1.4,1.,.9,.2,p=-.3),7.2,.034); mu.add(note('vcp',57,1.6,1.,.6,.4,p=-.1),6.9,.050)
mu.add(note('vcp',62,1.2,1.,.25,.5,p=-.1),8.80,.085); mu.add(note('vcp',65,1.0,1.,.2,.5,p=-.1),9.45,.090)      # ozlem: tek celloda uc nota
for m,g,ins in ((38,.24,'cb'),(50,.15,'vc'),(57,.13,'va'),(65,.11,'va'),(74,.075,'vn'),(76,.050,'vnp')): mu.add(note(ins,m,1.0,1.,.03,.25,p=(m%5-2)*.2),KES,g)
mu.add(note('vc',69,.9,1.,.08,.3,p=-.1),KES+.02,.10); kes(mu,11.21,.03)
mu.add(braam(27,1.0,1.,.9),11.25,.42)
for i,m in enumerate((62,63,68,69,75,80)): mu.add(note('vat' if m<66 else 'vnt',m,.55,1.,.006,.10,p=(-.5,.4,-.2,.5,0,.3)[i]),11.25,.10)
kes(mu,11.95,.04)
mu.add(note('cb',38,2.1,1.,.5,.04),13.0,.17); mu.add(note('vnp',86,1.6,1.,.8,.04,p=.3),13.0,.045)
for m,t0,g in ((50,13.6,.10),(56,14.0,.11),(63,14.35,.12),(68,14.6,.12)): mu.add(note('vct' if m<55 else 'vat',m,15.20-t0,1.,.4,.02,p=(m%3-1)*.4),t0,g)
kes(mu,15.21,.03)
mu.add(braam(26,2.8,1.,1.),15.25,.42); mu.add(timp(1,3,1.,.92),15.25,.36); nabiz(15.25,18.2,P2,.34,.48,(.48,.74)); pad((38,50,57,62),15.25,1.5,.16,('cb','vc','va','vn'),.04,.05); pad((36,48,55,63),16.75,1.45,.17,('cb','vc','va','vn'),.04,.03); mu.add(note('hn',57,1.3,1.,.06,.1,p=-.2),15.3,.16); mu.add(note('hn',60,1.3,1.,.06,.1,p=.2),16.78,.17); mu.add(note('tb',36,1.4,1.,.04,.05),16.75,.25); mu.add(note('vnt',84,1.3,1.,.9,.02,p=.3),16.9,.09)
kes(mu,18.20,.04)
nabiz(18.25,22.7,P1,.18,.38,(.24,.58)); pad((38,50,56),18.3,4.3,.12,('cb','vc','va'),.5,.03); mu.add(note('vnt',80,2.4,1.,1.6,.02,p=.3),20.25,.09); mu.add(note('hn',50,1.0,1.,.7,.02,p=-.2),21.65,.15); mu.add(note('tb',38,1.0,1.,.7,.02),21.65,.20)
kes(mu,22.70,.03); mu.add(note('cb',38,2.0,1.,.8,.02),22.95,.10); mu.add(note('vnp',81,1.8,1.,1.,.02,p=.2),23.1,.030); mu.add(note('vnp',82,1.0,1.,.8,.02,p=-.3),23.9,.034); kes(mu,SIYAH-.02,.02)
# ================= MIKS
wet=hall(mu.x,2.6,.20,4200)
for a_,b_ in ((5.24,6.2),(11.99,13.0),(22.74,23.6),(SIYAH,END+1.)): wet[int(a_*SR):int(b_*SR)]*=.14
_t=np.arange(len(mu.x))/SR; gm=np.interp(_t,[0,5.20,5.24,8.72,8.76,11.2,11.24,12.98,13.02,15.2,15.24,22.7,22.74,24.92,24.95],[2.0,2.0,1.7,1.7,1.3,1.3,1.1,1.1,1.6,1.7,1.,1.05,1.7,1.7,1.])[:,None]; gf=np.interp(_t,[0,5.20,5.24,8.72,8.76,24.92,24.95],[1.35,1.45,1.25,1.25,1.,1.1,1.])[:,None]; M=(mu.x+wet)*gm; fx.x*=gf; e=np.abs(dry).max(1); a=np.exp(-1/(.16*SR)); s=np.maximum(lfilter([1-a],[1,-a],e),0); s=np.clip(s/.055,0,1); s=np.maximum(s,np.concatenate([s[int(.05*SR):],np.zeros(int(.05*SR))]))
MD=duck(M,s,4.,11.5,8.)*.92; FD=duck(fx.x,s,5.,12.5,10.)*.72; mix=vo.x*1.42+MD+FD
n=int(END*SR); mix=mix[:n]; q=int(.10*SR); mix[-q:]*=np.linspace(1,0,q)[:,None]**1.1; mix=hp(mix,33,3); mix=mix+bp(mix,95,210)*.16
import pyloudnorm as pl
mt=pl.Meter(SR); g=-13.2-mt.integrated_loudness(mix); mix=limit(mix*db(g),db(-2.3)); sf.write(Q+'ses.wav',mix.astype(np.float32),SR,subtype='PCM_24')
for nm,x in (('vo',vo.x*1.42),('mu',MD),('fx',FD)): sf.write(Q+f'stem_{nm}.wav',(x[:n]*db(g)).astype(np.float32),SR)
print('LUFS',round(mt.integrated_loudness(mix),2),'tepe',round(20*np.log10(np.abs(resample_poly(mix,4,1,axis=0)).max()),2),'sure',len(mix)/SR)
