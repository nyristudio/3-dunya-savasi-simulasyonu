import numpy as np,soundfile as sf,glob,re,os,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
SR=48000; V='/home/claude/ww3/audio/vsco/'
N={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
rng=np.random.default_rng(347)
def db(x): return 10**(x/20)
def filt(x,kind,f,order=2):
    return sosfilt(butter(order,f,kind,fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return filt(x,'low',f,o)
def hp(x,f,o=2): return filt(x,'high',f,o)
def bp(x,a,b,o=2): return filt(x,'band',[a,b],o)
def st(x): return np.stack([x,x],1) if x.ndim==1 else x
def pan(x,p):
    x=x.mean(1) if x.ndim>1 else x; a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.0
_c={}
def rd(p):
    if p not in _c:
        x,sr=sf.read(p); x=st(x.astype(np.float32))
        if sr!=SR: x=resample_poly(x,SR//100,sr//100,axis=0).astype(np.float32)
        _c[p]=x
    return _c[p]
def rs(x,ratio): # ratio>1 : daha tiz/kisa
    n=int(len(x)/ratio); i=np.arange(n)*ratio; k=i.astype(int); k=np.minimum(k,len(x)-2); f=(i-k)[:,None]
    return x[k]*(1-f)+x[k+1]*f
def bank(d,pat):
    b={}
    for p in glob.glob(V+d+'/*.wav'):
        o=os.path.basename(p)
        if not re.search(pat,o): continue
        m=re.search(r'_([A-G]#?)(\d)_',o)
        if m: b.setdefault(N[m[1]]+12*(int(m[2])+2),p)
    return b
B={'vc':bank('Strings/Cello Section/susvib','_v3_'),'vcp':bank('Strings/Cello Section/susvib','_v1_'),'vct':bank('Strings/Cello Section/trem','.'),
 'cb':bank('Strings/Solo Contrabass/SusVib','_v3_'),'va':bank('Strings/Viola Section/susvib','_v2_'),'vat':bank('Strings/Viola Section/trem','.'),
 'vn':bank('Strings/Violin Section/susVib','_v2'),'vnp':bank('Strings/Violin Section/susVib','_v1'),'vnt':bank('Strings/Violin Section/Trem','.'),
 'hn':bank('Brass/F Horn/sus','_v3_'),'hnp':bank('Brass/F Horn/sus','_v1_'),'tb':bank('Brass/Tuba/sus','_v[23]_'),'tn':bank('Brass/Tenor Trombone/sus','_v[23]_'),
 'sp':bank('Strings/Cello Section/spic','_v[23]_')}
def note(inst,m,dur,vel=1.,att=.05,rel=.4,start=.0,p=0.):
    b=B[inst]; k=min(b,key=lambda q:abs(q-m)); x=rd(b[k])[int(start*SR):]; x=rs(x,2**((m-k)/12))
    pk=np.abs(x[:int(2*SR)]).max()+1e-6; n=int((dur+rel)*SR)
    if len(x)<n: # uzat: govdeyi capraz gecisle donguye al
        a=int(.9*SR); e=max(a+int(.8*SR),int(len(x)*.72)); body=x[a:e]; cf=int(.35*SR); y=x[:e].copy()
        while len(y)<n:
            w=np.linspace(0,1,cf)[:,None]; y[-cf:]=y[-cf:]*np.sqrt(1-w)+body[:cf]*np.sqrt(w); y=np.concatenate([y,body[cf:]])
        x=y
    x=x[:n]/pk*vel; env=np.ones(n); a=max(2,int(att*SR)); env[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; r=int(rel*SR); env[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2
    x=x*env[:,None]
    if p: x=x*np.array([[1-max(0,p)*.6,1+min(0,p)*.6]])
    return x
class Mix:
    def __init__(s,T): s.n=int(T*SR)+SR; s.x=np.zeros((s.n,2),np.float64)
    def add(s,x,t,g=1.):
        x=st(np.asarray(x)); i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        k=min(len(x),s.n-i)
        if k>0: s.x[i:i+k]+=x[:k]*g
_ir={}
def ir(sec,dark=4500,pre=.02,seed=1):
    k=(sec,dark,pre,seed)
    if k not in _ir:
        r=np.random.default_rng(seed); n=int(sec*SR*1.3); t=np.arange(n)/SR; x=r.standard_normal((n,2))
        y=x*np.exp(-6.9*t/sec)[:,None]; y=lp(y,dark,1); lo=lp(x*np.exp(-6.9*t/(sec*.65))[:,None],400,1); y=hp(y+lo*.3,90,1)
        y=np.concatenate([np.zeros((int(pre*SR),2)),y]); _ir[k]=y/np.sqrt((y**2).sum()/2)
    return _ir[k]
def verb(x,sec=3.,wet=.3,dark=4500,pre=.02,seed=1):
    h=ir(sec,dark,pre,seed); w=np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)+int(sec*SR)] for c in (0,1)],1); y=np.zeros((len(w),2)); y[:len(x)]=x; return y+w*wet
def noise(sec,ch=2): return rng.standard_normal((int(sec*SR),ch))
def tt(sec): return np.arange(int(sec*SR))/SR
def sat(x,d=1.5): return np.tanh(x*d)/np.tanh(d)
def boom(sec=4.,f0=68,f1=27,g=1.,body=1.):
    t=tt(sec); ph=2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*7))/SR; s=np.sin(ph)*np.exp(-t*1.5)*(1-np.exp(-t*400))
    k=lp(noise(sec),900)*np.exp(-t*9)[:,None]*.9; r=lp(noise(sec),160)*np.exp(-t*1.9)[:,None]*3.2*body
    return sat(st(s)*1.05+k+r,1.7)*g
def drum(name='BDrumNewhit_v7_rr1_Sum',pitch=1.,g=1.):
    x=rd(V+f'Percussion/{name}.wav'); x=rs(x,pitch); return x/np.abs(x).max()*g
def timp(i=2,v=4,g=1.,pitch=1.):
    x=rs(rd(V+f'Percussion/Timpani/Timpani{i}_Hit_v{v}_rr1_Sum.wav'),pitch); return x/np.abs(x).max()*g
def gong(k='gong_hit_ff',pitch=.6,g=1.): x=rs(rd(V+f'VSCO 1 Percussion/varMetal/Gong/{k}.wav'),pitch); return x/np.abs(x).max()*g
def braam(m=38,sec=4.,g=1.,bright=1.):
    t=tt(sec); f=440*2**((m-69)/12); out=np.zeros((len(t),2))
    for det,p in [(-.11,-.8),(-.05,.5),(0,0),(.06,-.4),(.12,.8)]:
        ph=np.cumsum(np.full(len(t),f*2**(det/12))*(1+.0025*np.sin(2*np.pi*5.1*t+det*40)))/SR
        saw=2*((ph+rng.random())%1)-1; saw2=2*((ph*2.003)%1)-1; out+=pan(saw+.35*saw2,p)
    out/=5; env=(1-np.exp(-t*22))*np.exp(-t*(3.2/sec)); cut=180+1900*bright*np.exp(-t*1.6)*(1-np.exp(-t*30))
    y=np.zeros_like(out); z=np.zeros(2); z2=np.zeros(2); a=1-np.exp(-2*np.pi*cut/SR)
    from scipy.signal import lfilter
    # zamanla kapanan filtre: 6 sabit bant arasinda gecis
    fs=np.geomspace(cut.min()+1,cut.max(),7); bands=[lp(out,ff,2) for ff in fs]; idx=np.interp(np.log(cut),np.log(fs),np.arange(7)); k=np.minimum(idx.astype(int),5); fr=(idx-k)[:,None]
    stck=np.stack(bands); ii=np.arange(len(t)); y=stck[k,ii]*(1-fr)+stck[k+1,ii]*fr
    y=y*env[:,None]*1.8
    for inst,mm,v in [('tb',m,.7),('tb',m-12 if m-12>=34 else m,.5),('hn',m+12,.45),('tn',m+7 if m+7>=46 else m+12,.35)]:
        s=note(inst,mm,sec*.55,v,att=.03,rel=sec*.4); L=min(len(s),len(y)); y[:L]+=s[:L]
    return sat(y,1.6)*g
def riser(sec=3.,g=1.,f0=200,f1=5000):
    t=tt(sec); u=t/sec; x=noise(sec); fs=np.geomspace(f0,f1,8); b=np.stack([bp(x,ff*.7,min(ff*1.4,20000)) for ff in fs]); idx=u**1.6*7; k=np.minimum(idx.astype(int),6); fr=(idx-k)[:,None]; ii=np.arange(len(t))
    y=(b[k,ii]*(1-fr)+b[k+1,ii]*fr)*(u**2.6)[:,None]
    f=110*2**(u**2*2); ph=2*np.pi*np.cumsum(f)/SR; y+=st((np.sin(ph)+.4*np.sin(2.01*ph))*u**3)*.35
    return y*g
def revswell(x,g=1.): return x[::-1]*g
def norm(x,p=1.): return x/(np.abs(x).max()+1e-9)*p
def dec(path):
    r=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True); return np.frombuffer(r.stdout,np.float32).reshape(-1,2).astype(np.float64)
