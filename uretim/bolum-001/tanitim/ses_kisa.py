import sys,ast; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/kisa']
from snd import *; from tlk import VO,END,K,CUT,at
from scipy.signal import lfilter
A='/home/claude/ww3/audio/'; Q='/home/claude/ww3/kisa/'; T=END+1.5; C=dict(CUT)
# efekt ve miks islevleri 1. bolumden (yalniz tanimlar alinir, eski akis calismaz)
_t=ast.parse(open('/home/claude/ww3/engine/score.py').read())
def _f(b):
    for x in b:
        if isinstance(x,ast.FunctionDef): yield x
exec(compile(ast.Module(body=list(_f(_t.body)),type_ignores=[]),'score','exec'))
vo,fx,mu=Mix(T),Mix(T),Mix(T)
src={'ogul':dec(A+'ogul.mp3'),'vo2':sf.read(Q+'vo2_hizli.wav')[0],'vo3':sf.read(Q+'vo3_hizli.wav')[0]}
for k,a,b,t in VO:
    q=1. if k=='ogul' else K; x=seg(k,a/q,b/q,.004,.03); y=phone(x,.62) if k=='ogul' else anl(x); vo.add(y,t)
dry=vo.x.copy(); w=np.stack([fftconvolve(dry[:,c],ir(1.3,3600,.028,7)[:,c])[:len(dry)] for c in (0,1)],1); vo.x=dry+hp(w,220)*.030
# ================= EFEKTLER
def ek(x,t,g=1.): fx.add(x,t,g)
def kapi_ses(g=1.):   # agir celik kapi
    t=tt(1.1); y=sum(np.sin(2*np.pi*f*t+f)*np.exp(-t*d)/d*9 for f,d in ((61,7),(97,9),(143,13),(211,17),(389,26),(617,34))); y=y+bp(noise(1.1,1)[:,0],700,5200)*np.exp(-t*34)*1.7+lp(noise(1.1,1)[:,0],220)*np.exp(-t*8)*3.; return verb(st(sat(y*.55,1.7)),2.2,.32,3600)*g
def sayac(i):         # her saniye: tik; son 5 sn sertlesir
    s=i>=15; g=.20+.010*i+(.16 if s else 0); return tick(g,2500 if i%2==0 else 1900)+(np.pad(st(np.sin(2*np.pi*1180*tt(.07))*np.exp(-tt(.07)*60)),((0,int(.01*SR)),(0,0)))*.16 if s else 0)
for i in range(20): ek(sayac(i),float(i),1. if i<18 else .72)
# --- acilis: secim
ek(boom(4.0,76,27),0.,1.0); ek(kapi_ses(.55),0.); ek(expl(2.0,.26),0.); ek(env(sea(2.0,9,900),.02,.4),0.,.22)
ek(whoosh(.55,240,3200,.42,.55),1.42); ek(chain(.24),1.50)
# --- harita
ek(boom(2.4,72,34),1.75,.55); ek(siren(2.9,.050),1.75)
for j in range(4): ek(whoosh(.6,260,2700+200*j,.15),1.95+j*.22)
ek(whoosh(1.2,120,1500,.24,.8),2.6); ek(ping(880,.24),3.10); ek(ping(1320,.12),3.20); ek(env(riser(1.0,.34,180,4600),0,.004),3.25)
# --- A
ek(expl(2.2,.40),4.23); ek(boom(3.4,76,28),4.25,.88); ek(chain(.40),4.55); ek(env(sea(3.6,9,900),.1,.2),4.25,.28)
ek(whoosh(.36,300,3000,.26),5.20); ek(boom(2.4,64,30),5.5,.55); ek(env(rainb(2.25),.05,.1),5.5,.16)
# --- B
ek(whoosh(.40,300,3000,.30),7.42); ek(boom(3.4,68,27),7.75,.80); ek(horn_ship(2.6,58,.33),7.78); ek(env(sea(4.8,12,1100),.1,.2),7.75,.17)
for a_g,p in ((8.5,.5),(10.6,-.5)):
    t_=tt(.42); f=1500+700*np.sin(np.pi*t_/.42)**.6-900*(t_/.42)**2; y=np.sin(2*np.pi*np.cumsum(f)/SR+2.*np.sin(2*np.pi*np.cumsum(f*.5)/SR))*np.sin(np.pi*t_/.42); ek(verb(pan(y,p),2.,.6,4500),a_g,.030)
ek(whoosh(.36,300,2600,.22),9.44); ek(boom(2.2,60,30),9.75,.46); ek(verb(lp(expl(2.4,1.),520),5.,1.,1200),10.5,.26); ek(verb(lp(expl(2.2,1.),520),5.,1.,1200),11.5,.24); ek(env(riser(1.5,.42,180,4600),0,.004),11.0)
# --- acele et
ek(powerdown(1.0,.36),12.5); ek(boom(2.2,70,32),12.5,.62)
def alarm(g): t=tt(.22); return st(bp((np.sign(np.sin(2*np.pi*392*t))*.5+np.sin(2*np.pi*392*t)),260,2200)*np.clip(t/.01,0,1)*np.clip((.22-t)/.05,0,1))*g
for a_ in (12.5,13.0,13.5): ek(verb(alarm(.055),1.6,.5,3000),a_)
for a_ in (12.75,13.25): ek(heartb(.70),a_)
# --- radar / gemi
ek(env(st(np.sin(2*np.pi*60*tt(2.1))*.5+np.sin(2*np.pi*180*tt(2.1))*.12)+bp(noise(2.1),2500,7000)*.05,.05,.1),13.75,.075); ek(ping(620,.13),13.80)
r0=13.75+(1.22-.62)
for i in range(3): ek(ping(1180,.42-.03*i),r0+i*.62); ek(tick(.24,3000),r0+i*.62)
ek(boom(2.2,58,28),15.75,.52); ek(env(sea(1.1,21,800),.05,.05),15.72,.50); ek(horn_ship(1.05,46,.66),15.78); ek(creak(.9,.13),15.95)
# --- telefon: her sey susar, yalniz titresim
z0,z1=int(16.71*SR),int(16.75*SR); fx.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; fx.x[z1:]=0
for i in (17,18,19): ek(sayac(i),float(i),.62 if i==17 else .50)
ek(buzz(.57,.40),16.76); ek(buzz(.20,.40),17.75); ek(env(rainb(3.3),.1,.02),16.76,.20); ek(tick(.35,1700),18.0)
ek(env(bp(noise(1.9),500,3000),.02,.02),18.0,.014); ek(heartb(.60),18.0); ek(heartb(.70),19.0); ek(env(riser(.75,.44,260,5200),0,.004),19.25)
# --- kapi kapanir
ek(kapi_ses(1.05),20.0); ek(boom(3.0,84,26),20.0,1.05); ek(expl(1.4,.34),20.0); ek(gong('gong_hit_f',.55),20.0,.18); ek(heartb(.55),20.5)
# --- bos koltuk: davet
ek(boom(2.4,66,28),21.0,.60); ek(whoosh(.36,300,2600,.20),20.68); ek(env(st(np.sin(2*np.pi*50*tt(2.2))*.6+np.sin(2*np.pi*100.3*tt(2.2))*.35)+lp(noise(2.2),200)*.9,.1,.1),21.0,.050)
for a_ in (21.5,22.0): ek(heartb(.62),a_)
ek(boom(1.6,60,30),22.5,.40); ek(env(riser(.62,.34,240,5000),0,.004),22.62)
# ================= MUZIK (Re minor / hicaz, 120 vuru: her tik dortlukte)
def nabiz(t0,t1,pat,g0,g1,dr=(.24,.40),kk=0):
    k=kk; t=t0
    while t<t1-.02:
        u=(t-t0)/(t1-t0); m=pat[k%8]; mu.add(note('sp',m if m>=36 else 46,.20,1.,.003,.12),t,lerp_(g0,g1,u)*(1.22 if k%4==0 else .88))
        if k%2==0: mu.add(drum('BDrumNewhit_v5_rr%d_Sum'%(1+(k//2)%2),.70),t,lerp_(*dr,u)*(1. if k%4==0 else .62))
        if k%8 in (3,7): mu.add(drum('BDrumNewhit_v4_rr1_Sum',.98),t,lerp_(*dr,u)*.42)
        t+=.25; k+=1
lerp_=lambda a,b,u: a+(b-a)*u
mu.add(braam(38,2.2,1.,1.0),0.,.36); mu.add(braam(26,2.2,1.,.5),0.,.26); mu.add(timp(1,4 if os.path.exists(V+'Percussion/Timpani/Timpani1_Hit_v4_rr1_Sum.wav') else 3,1.,.92),0.,.42)
nabiz(0.,1.75,(38,38,50,38,38,51,38,50),.16,.20,(.0,.0))
nabiz(1.75,4.25,(38,38,50,38,39,38,50,41),.17,.28,(.20,.38),kk=1)
for m,t0,d,g in ((38,1.8,2.3,.22),(45,2.3,1.8,.18),(50,3.0,1.2,.20)): mu.add(note('tb' if m<48 else 'hn',m,d,1.,.5,.15),t0,g)
for m,t0 in ((62,2.2),(66,3.2)): mu.add(note('vat',m,1.0,1.,.4,.15,p=.35),t0,.10)
nabiz(4.25,7.75,(38,38,41,38,44,38,43,41),.21,.32,(.28,.42)); pad((38,50,53,57),4.25,3.0,.14,('cb','vc','va','va'),.35,.6); mu.add(note('hn',50,1.6,1.,.4,.5,p=.2),5.6,.13)
nabiz(7.75,9.75,(46,46,53,46,46,46,57,53),.17,.22,(.22,.30)); pad((34,46,53,58,62),7.75,1.75,.115,('cb','vc','vc','va','vn'),.35,.5); mu.add(note('hn',57,1.6,1.,.3,.4,p=-.2),7.95,.10)
nabiz(9.75,12.5,(45,45,52,45,46,45,52,49),.24,.42,(.32,.60)); pad((33,45,52,57,61),9.75,2.6,.17,('cb','vc','vc','va','vn'),.35,.15); mu.add(note('hn',57,2.2,1.,.5,.25,p=-.2),9.9,.14); mu.add(note('vnt',73,1.9,1.,1.2,.06,p=.3),10.55,.10); mu.add(note('tb',45,1.4,1.,.7,.08),11.05,.20)
mu.add(braam(38,2.0,1.,.6),12.5,.26); mu.add(note('cb',38,4.1,1.,.3,.06),12.55,.22); mu.add(note('vnp',86,3.9,1.,.9,.06,p=.4),12.7,.042); mu.add(note('vnp',87,2.6,1.,1.2,.06,p=-.4),13.9,.044)
for m,t0,g in ((50,13.9,.12),(51,14.6,.12),(57,15.2,.13),(63,15.75,.14),(68,15.95,.13)): mu.add(note('vct' if m<55 else 'vat',m,16.70-t0,1.,.6,.03,p=(m%3-1)*.4),t0,g)
for i,t in enumerate((15.75,16.0,16.25,16.375,16.5,16.625)): mu.add(drum('BDrumNewhit_v6_rr%d_Sum'%(1+i%2),.78),t,.18+.06*i)
z0,z1=int(16.72*SR),int(16.75*SR); mu.x[z0:z1]*=np.linspace(1,0,z1-z0)[:,None]; mu.x[z1:]=0
mu.add(note('vnp',81,1.9,1.,.9,.02,p=.2),18.05,.075); mu.add(note('cb',38,1.9,1.,.9,.02),18.05,.16)
mu.add(braam(38,1.6,1.,.75),20.0,.42)
mu.add(note('cb',38,1.9,1.,.4,.3),21.05,.22); pad((50,57,62),21.1,1.7,.10,('vc','va','va'),.6,.4); mu.add(note('hn',50,.7,1.,.12,.1,p=.2),22.48,.16); mu.add(note('hn',57,.7,1.,.12,.1,p=-.2),22.48,.14)
# ================= MIKS (1. bolumdeki zincir)
wet=hall(mu.x,2.6,.20,4200); wet[int(16.75*SR):int(18.*SR)]*=.0; M=mu.x+wet
def duck(x,s,lo,md,hi):
    a=lp(x,260,2); c=hp(x,5200,2); b=x-a-c; return a*db(-lo*s)[:,None]+b*db(-md*s)[:,None]+c*db(-hi*s)[:,None]
e=np.abs(dry).max(1); a=np.exp(-1/(.16*SR)); s=np.maximum(lfilter([1-a],[1,-a],e),0); s=np.clip(s/.070,0,1); s=np.maximum(s,np.concatenate([s[int(.05*SR):],np.zeros(int(.05*SR))]))
MD=duck(M,s,4.,11.5,8.)*.92; FD=duck(fx.x,s,5.,13.,10.)*.70; mix=vo.x*1.42+MD+FD
n=int(END*SR); mix=mix[:n]; q=int(.18*SR); mix[-q:]*=np.linspace(1,0,q)[:,None]**1.1; mix=hp(mix,33,3); mix=mix+bp(mix,95,210)*.16
import pyloudnorm as pl
mt=pl.Meter(SR); g=-13.2-mt.integrated_loudness(mix); mix=limit(mix*db(g)); sf.write(Q+'ses.wav',mix.astype(np.float32),SR,subtype='PCM_24')
for nm,x in (('vo',vo.x*1.42),('mu',MD),('fx',FD)): sf.write(Q+f'stem_{nm}.wav',(x[:n]*db(g)).astype(np.float32),SR)
print('LUFS',round(mt.integrated_loudness(mix),2),'tepe',round(20*np.log10(np.abs(resample_poly(mix,4,1,axis=0)).max()),2),'sure',len(mix)/SR)
