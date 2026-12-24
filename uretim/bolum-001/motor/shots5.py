import os
from fx import *
from fx import _grid
from shots4 import em,haze,cap,A
import shots1 as s1
# ---- canli su
def wmask(name):
    P_=A(name,lambda:Plate(name)); h,w=P_.h,P_.w; m=np.zeros((h//4,w//4),np.uint8); d=cv2.resize(P_.d,(w//4,h//4),interpolation=cv2.INTER_AREA)
    if name=='kapat':
        m[int(.576*h/4):]=255; med=np.median(d,1)[:,None]; ob=((d>med+.055)&(np.arange(h//4)[:,None]>.62*h/4)).astype(np.uint8)*255; ob=cv2.dilate(ob,np.ones((9,9),np.uint8)); m[ob>0]=0; m[int(.545*h/4):int(.60*h/4),:int(.09*w/4)]=0
    else:
        pl=np.float32([(0,.604),(.10,.592),(.20,.597),(.265,.597),(.30,.610),(.40,.618),(.50,.6215),(.60,.612),(.645,.598),(1,.602),(1,1.),(.875,1.),(.74,.925),(.52,.868),(.40,.838),(.385,.775),(.25,.745),(.125,.690),(0,.672)])*[w/4,h/4]; cv2.fillPoly(m,[np.round(pl).astype(np.int32)],255); m=cv2.erode(m,np.ones((5,5),np.uint8))
    return cv2.GaussianBlur(m,(0,0),2.2).astype(np.float32)/255
@functools.lru_cache(None)
def wave(seed,lam=24.,bw=.55):
    n=512; r=np.random.default_rng(seed); f=np.fft.fftfreq(n); fx,fy=np.meshgrid(f,f); k=np.hypot(fx*.62,fy); k0=1/lam; S_=np.exp(-((np.log(np.maximum(k,1e-6)/k0))/bw)**2); S_[0,0]=0; x=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*S_).real; return ((x-x.mean())/x.std()).astype(np.float32)
def water(name,yh,t,amp=11.,sp=1.):
    P_=A(name,lambda:Plate(name)); mk=A(name+'wm',lambda:wmask(name)); out={}
    def f(mx,my,dp):
        x=cv2.resize(mx,(W//2,H//2),interpolation=cv2.INTER_LINEAR); y=cv2.resize(my,(W//2,H//2),interpolation=cv2.INTER_LINEAR); yy=np.clip((y/P_.h-yh)/(1-yh),0,1); Z=1/(yy+.075); u=(x/P_.w-.5)*Z*165; v=Z*150
        s=lambda tex,a,b,c,e: cv2.remap(tex,((u*a+c)%512).astype(np.float32),((v*b+e)%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        n1=s(wave(51,44.),1.,1.1,t*9*sp,t*20*sp); n2=s(noise(512,2.4,53),1.3,1.9,t*16*sp,t*40*sp); m=cv2.remap(mk,x/4,y/4,cv2.INTER_LINEAR); out['g']=(n1*.55+n2*.6)*m
        T=1.5/sp; p1=(t/T)%1; p2=(p1+.5)%1; L=amp*2.6*(.05+yy**1.1)*m; sw=amp*.20*(.05+yy)*m*n1; dx_,dy_=.34,-.94   # izleyiciye dogru akis; hafif sallanma
        q=lambda ph: (up((L*(ph-.5)*dx_+sw*.6)),up((L*(ph-.5)*dy_+sw)))
        d1=q(p1); d2=q(p2); return d1[0],d1[1],d2[0],d2[1],float(abs(2*p1-1))
    return f,out
def glint(im,out,k=.30): return im*(1+k*up(out['g'])[:,:,None]).clip(.45,2.1)
# ---- gosterge: 4 cubuk
ST=[('ORDU',62),('EKONOMİ',48),('DİPLOMASİ',55),('MORAL',71)]
def stats(fr,t,a,ch=None,cp=0.,vals=None):
    if a<=0: return
    x0,w,gp,y=62,222,22,352
    for i,(nm,v0) in enumerate(ST):
        v=vals[i] if vals else v0; d=(ch or {}).get(i,0); x=x0+i*(w+gp); rect(fr,x-10,y-10,w+20,86,(6,10,14),.50*a)
        put(fr,nm,x,y-7,'lab',30,(190,203,212),a,'l',2,5,.6); vv=v+d*cp; c=(255,255,255) if not d else ((96,226,140) if d>0 else (255,92,78)); put(fr,str(int(round(vv))),x+w,y-13,'subb',40,c,a,'r',0,5,.6)
        rect(fr,x,y+44,w,8,(255,255,255),.16*a); rect(fr,x,y+44,w*v/100,8,(232,238,242),.92*a)
        if d and cp>0:
            bl=.65+.35*math.sin(t*14); lo,hi=sorted((v,vv)); rect(fr,x+w*lo/100,y+44,w*(hi-lo)/100,8,c,a*bl); put(fr,('▲' if 0 else ('+' if d>0 else '−'))+str(abs(d)),x+w,y+54,'subb',34,c,a*cp,'r',0,5,.7)
def card(fr,x,y,let,ttl,a,sel=1.,w=None,col=(226,48,42)):
    if a<=0: return
    s=118; k=eo(a); x=x-60*(1-k); rect(fr,x,y,s,s,col,a*sel); put(fr,let,x+s/2,y-24,'big',142,(255,255,255),a*sel,'c',0,6,.5); put(fr,ttl,x+s+28,y-20,'big',136,(255,255,255),a*sel,'l',1,12,.85)
def line2(fr,x,y,s,a,col=(226,234,240)): put(fr,s,x,y,'sub',46,col,a,'l',.6,8,.85)
# ---- S11a: BOGAZI KAPAT
def s_kapat(t,u,n):
    P_=A('kapat',lambda:Plate('kapat')); k=u/4.2; sx,sy,r=shake(t,6,.45,12); wf,o=water('kapat',.572,t,12); im,d=P_.render(zoom=1.10+.075*eio(k*.9+.05),cx=.51-.02*k,cy=.5-.012*k,rot=r,sx=sx,sy=sy,ox=lerp(46,-40,k),oy=6,z=.05*k,f=.25,thick=.14,warp=wf); im=glint(im,o,.30)
    im=im*np.float32([.92,.88,.88]); L=im.max(2); hot=np.clip(im[:,:,2]-np.maximum(im[:,:,0],im[:,:,1])-.10,0,1); bk=.35+1.5*(math.sin(t*5.2)>.1); im+=(hot*(bk-1))[:,:,None]*np.float32([.2,.2,1.1])
    fg=up(fog(t,W//4,H//4,1.25,24,-6,33)); Y=_grid(W,H)[1]; sky=np.clip((1130-Y)/420,0,1); bm=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(L-.30,0),(W//4,H//4)),(0,0),12),(W,H)); im+=(bm*fg*sky*.75)[:,:,None]*np.float32([1.15,1.0,.85]); im=im*(1-(fg*sky*.22)[:,:,None])
    # suzulen isildak
    a0=-1.15+.55*math.sin((t-38.)*.75); ax,ay=430,1010; X,Y=_grid(W//4,H//4); X=X*4-ax; Y=Y*4-ay; rr=np.hypot(X,Y); an=np.arctan2(Y,X)-a0; be=np.exp(-(an/(.028+.00002*rr))**2)*np.exp(-rr/760)*(np.cos(an)>0)*np.clip(rr/60,0,1); be=up(cv2.GaussianBlur(be.astype(np.float32),(0,0),2.2)); im+=(be*(.35+.75*fg)*.62*np.clip(1-d*3,0,1))[:,:,None]*np.float32([1.1,1.,.9])
    im+=np.float32([.7,.75,.9])*math.exp(-u*11)*.5
    return finish(im,n,'cold',sat=1.02,con=.30,bloom=.5,thr=.5,vig=.6,streak=.55)
def s_kapat_ui(fr,t,u,n):
    a=ss(.10,.40,u); o=1-ss(4.0,4.2,u); dark(fr,1130,1560,.42); stats(fr,t,ss(.0,.35,u),{3:12,1:-18},ss(1.1,1.9,u)); card(fr,80,1190,'A','BOĞAZI KAPAT',a*o); 
# ---- S11b: AC
def gulls(im,t,n=9,seed=5):
    r=np.random.default_rng(seed); l=np.zeros((H,W),np.float32)
    for i in range(n):
        sp=lerp(95,210,r.random())*(1 if r.random()<.5 else -1); y0=lerp(700,1330,r.random()); s=lerp(9,24,((y0-700)/630)**.8*.8+.2*r.random()); x=(r.random()*(W+300)+t*sp)%(W+300)-150; y=y0+22*math.sin(t*.9+i)+12*math.sin(t*2.1+i*2); fl=math.sin(t*(7.5+3*r.random())+i*1.7); g=.35 if (int(t*.7+i)%3==0) else 1.; fl*=g; q=[]
        for sg in (-1,1): q.append(np.array([[x,y],[x+sg*s*.75,y-s*(.42*fl+.12)],[x+sg*s*1.65,y-s*(.10*fl-.22*fl*fl+.02)]]))
        for w_ in q: cv2.polylines(l,[np.round(w_*8).astype(np.int32)],False,.92,max(1,int(s*.17)),cv2.LINE_AA,3)
        cv2.line(l,(int(x*8),int((y-s*.05)*8)),(int((x+np.sign(sp)*s*.42)*8),int((y+s*.05)*8)),1.,max(2,int(s*.24)),cv2.LINE_AA,3)
    l=cv2.GaussianBlur(l,(0,0),.8)[:,:,None]; return im*(1-l*.86)+l*.86*np.float32([.13,.15,.18])
def s_ac(t,u,n):
    P_=A('ac2',lambda:Plate('ac2')); k=u/5.4; sx,sy,r=shake(t,6,.45,13); wf,o=water('ac2',.590,t,11,1.25); im,d=P_.render(zoom=1.05+.085*k,cx=.5-.01*k,cy=.5-.014*k,rot=r,sx=sx,sy=sy,ox=lerp(-15,17,k),oy=lerp(-3,5,k),z=.085*k,f=.12,thick=.22,warp=wf); im=glint(im,o,.26)
    fg=up(fog(t,W//4,H//4,1.2,30,-4,37)); w=np.clip((.30-d)/.3,0,1); Y=_grid(W,H)[1]; hz=w*(.30+.5*np.exp(-((Y-1010)/260)**2)); im=im*(1-(hz*fg*.55)[:,:,None])+(hz*fg*.55)[:,:,None]*np.float32([.50,.66,.84])
    im=gulls(im,t+3); im=im*np.float32([.84,.86,.90]); im+=np.float32([.55,.75,1.])*math.exp(-u*10)*.5
    x=ss(5.05,5.4,u); im=im*(1-.6*x)
    return finish(im,n,'warm',sat=.98,con=.34,bloom=.38,thr=.62,vig=.65)
def s_ac_ui(fr,t,u,n):
    a=ss(.10,.40,u); o=1-ss(5.1,5.4,u); dark(fr,1130,1560,.42); stats(fr,t,o,{2:16,3:-9},ss(1.3,2.1,u)); card(fr,80,1190,'B','BOĞAZI AÇ',a*o,col=(36,104,196))
# ---- S12: oyun kurali
def heart(sz):
    s=4; z=sz*s; im=np.zeros((z,z),np.uint8); th=np.linspace(0,2*np.pi,200); x=16*np.sin(th)**3; y=13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th); p=np.stack([z/2+x*z/36,z*.46-y*z/36],1); cv2.fillPoly(im,[np.round(p).astype(np.int32)],255); return cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA)
def person(sz):
    s=4; z=sz*s; im=np.zeros((z,z),np.uint8); cv2.circle(im,(int(z*.42),int(z*.30)),int(z*.17),255,-1); cv2.ellipse(im,(int(z*.42),int(z*.86)),(int(z*.32),int(z*.33)),0,180,360,255,-1); cv2.rectangle(im,(int(z*.74),int(z*.36)),(int(z*.81),int(z*.66)),255,-1); cv2.rectangle(im,(int(z*.625),int(z*.475)),(int(z*.925),int(z*.545)),255,-1); return cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA)
def bubble(sz):
    s=4; z=sz*s; im=np.zeros((z,z),np.uint8); cv2.ellipse(im,(z//2,int(z*.44)),(int(z*.42),int(z*.34)),0,0,360,255,-1); cv2.fillPoly(im,[np.int32([(z*.22,z*.62),(z*.18,z*.93),(z*.50,z*.74)])],255); return cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA)
def icon(fr,m,x,y,col,a,sc=1.):
    if sc!=1: m=cv2.resize(m,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
    m=m.astype(np.float32)/255; o=np.zeros(m.shape+(4,),np.float32); 
    for c in range(3): o[:,:,c]=m*col[2-c]
    o[:,:,3]=m; g=cv2.GaussianBlur(np.pad(m,24),(0,0),9); sh=np.zeros(g.shape+(4,),np.float32); sh[:,:,3]=np.clip(g*1.1,0,.75); blit(fr,sh,x-m.shape[1]/2-24,y-m.shape[0]/2-24,a); blit(fr,o,x-m.shape[1]/2,y-m.shape[0]/2,a)
def rule(fr,t,u,ic,col,big,sub,cnt=None):
    a=ss(.03,.16,u); pop=1+.42*math.exp(-u*9)*math.cos(u*22); dark(fr,1010,1560,.55); icon(fr,A(ic.__name__,lambda:ic(150)),165,1258,col,a,.98*pop); put(fr,big,278,1168,'big',122,(255,255,255),a,'l',1,12,.85); put(fr,sub,282,1300,'subb',50,(206,216,224),a,'l',2,8,.85)
def floaters(fr,t,u,ic,col,n=16,seed=3):
    r=np.random.default_rng(seed)
    for i in range(n):
        t0=r.random()*1.9; q=(u-t0)/1.5
        if 0<q<1: x=lerp(110,900,r.random())+26*math.sin(q*6+i); icon(fr,A(ic.__name__+'s',lambda:ic(64)),x,lerp(1180,470,q**.8),col,math.sin(math.pi*q)*.75,.45+.6*r.random())
def s_begeni(t,u,n):
    P_=A('kapat',lambda:Plate('kapat')); h=hit(t,48.05,16,7,9); sx,sy,r=shake(t,7,.7,14); wf,o=water('kapat',.572,t,9); k=u/2.3; im,d=P_.render(zoom=2.15+.20*k,cx=.545-.03*k,cy=.518,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],ox=lerp(-20,22,k),z=.04*k,f=.15,warp=wf); im=glint(im,o,.3); hot=np.clip(im[:,:,2]-np.maximum(im[:,:,0],im[:,:,1])-.10,0,1); im+=(hot*1.2*(math.sin(t*9)>0))[:,:,None]*np.float32([.2,.2,1.1]); fg=up(fog(t,W//4,H//4,1.4,40,-6,43)); im=im*(1-.22*fg[:,:,None])+.05*fg[:,:,None]; rain(im,t,170,6,.06,.10); im+=np.float32([.7,.8,1.])*math.exp(-u*14)*.6
    return finish(im,n,'cold',sat=1.02,con=.32,bloom=.5,thr=.5,vig=.75,streak=.5)
def s_begeni_ui(fr,t,u,n):
    floaters(fr,t,u,heart,(236,52,62)); v=62+23*eo((u-.75)/1.2); stats(fr,t,1.,None,0,[v,48,55,71]); rule(fr,t,u,heart,(236,52,62),'HER BEĞENİ','ORDUYA GÜÇ')
def s_takip(t,u,n):
    P_=A('asker',lambda:Plate('asker')); h=hit(t,50.27,16,7,9); sx,sy,r=shake(t,6,.7,15); k=eio(u/2.4); im,d=P_.render(zoom=lerp(2.7,2.15,k),cx=.5,cy=lerp(.665,.42,k),rot=r+h[2],sx=sx+h[0],sy=sy+h[1],oy=lerp(-14,14,k),z=.05,f=.5,thick=.2); fk=.86+.14*math.sin(t*13)+.10*math.sin(t*29); xx=np.linspace(0,1,W,dtype=np.float32)[None,:]; im=im*(1+(.40*fk*np.clip(xx-.4,0,1))[:,:,None]*np.float32([.25,.6,1.35])); rain(im,t,200,3,.085,.10); im+=np.float32([.7,.8,1.])*math.exp(-u*14)*.6
    return finish(im,n,'teal',sat=1.06,con=.30,bloom=.35,vig=.8)
def s_takip_ui(fr,t,u,n):
    floaters(fr,t,u,person,(255,255,255),12,8); stats(fr,t,1.,None,0,[85+6*eo((u-.75)/1.2),48,55,71]); rule(fr,t,u,person,(255,255,255),'HER ABONE' if os.environ.get('YAYIN')=='youtube' else 'HER TAKİP','CEPHEYE ASKER')
def s_yorum(t,u,n):
    c=A('masac',lambda:Clip('masa')); h=hit(t,52.47,14,7,9); k=eio(u/2.2); sx,sy,r=shake(t,4,.5,16); im=c.render(78+u*8,zoom=1.10+.28*k,cx=.5,cy=.545+.02*k,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],sharp=.5); im=im*(1-.12*math.sin(t*5)**2*np.float32([1,1,.2])); im+=np.float32([.7,.8,1.])*math.exp(-u*14)*.6
    x=ss(1.98,2.15,u); im=im*(1-x)
    return finish(im,n,'cold',sat=1.02,con=.28,bloom=.4,thr=.5,vig=.75)
def s_yorum_ui(fr,t,u,n):
    o=1-ss(1.98,2.13,u); stats(fr,t,o,None,0,[91,48,55,71]); 
    if o>0: rule(fr,t,u,bubble,(255,196,92),'HER YORUM','BİR EMİR') if o>.99 else None
# ---- S13: radar
def s_radar(t,u,n):
    import shots3 as s3
    g=s3.A('geo',s3.Geo); cx,cy=540,850; R0=470; sx,sy,r=shake(t,5,.6,17); q=2; w,h=W//q,H//q
    cam=A('rcam',lambda:s3.Cam(29.12,float(s3.merc(41.62)),1.95,0.,0.,-110)); 
    if 'rl' not in s1._a:
        l=np.zeros((H,W),np.uint8); s3.poly(l,cam,g.lod[.0006],255,g.bb,(27.,31.3,float(s3.merc(39.9)),float(s3.merc(43.4)))); s1._a['rl']=l
    l=s1._a['rl']; X,Y=_grid(W,H); dx,dy=X-cx,Y-cy; rr=np.hypot(dx,dy); th=np.arctan2(dy,dx); sw=(t-54.6)*2.55+2.1; ag=((sw-th)%(2*np.pi))/(2*np.pi); tr=np.exp(-ag*5.2); IN=np.clip((R0-rr)/2,0,1); ed=cv2.GaussianBlur(cv2.morphologyEx(l,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(np.float32)/255,(0,0),.9); nz=nsamp(noise(512,1.0,61),W,H,1.,int(sw*3)*37,0)
    v=IN*(.030+.115*tr+ed*(.22+1.0*tr)+(l>0)*(.030+.075*tr)*(1+.35*nz)+np.clip(nz-2.1,0,1)*.35*tr); 
    for k_ in (.25,.5,.75,1.): v+=np.exp(-((rr-R0*k_)/1.4)**2)*(.17+.25*tr)*(rr<R0+3)
    v+=IN*(np.exp(-(dx/1.2)**2)+np.exp(-(dy/1.2)**2))*.07; v+=IN*np.exp(-((ag*2*np.pi*rr)/2.4)**2)*.85*(rr>8)
    im=v[:,:,None]*np.float32([.42,1.05,.30])
    tick=((np.degrees(th)%5)<.55)*(rr>R0+8)*(rr<R0+np.where((np.degrees(th)%30)<.6,34,20)); im+=(tick*.34).astype(np.float32)[:,:,None]*np.float32([.42,1.,.3])
    # gemi izi: bogaza dogru iner
    on=u>1.22; k=clamp((u-1.22)/2.6); p,_=cam.pr(s3.M(lerp(29.40,29.205,k),lerp(41.96,41.60,k))); gt,_=cam.pr(s3.M(29.13,41.235)); s1._a['rp']=(p,gt,on,u)
    if on:
        a=math.exp(-(((u-1.22)%.62))*2.2); lay=np.zeros((H,W,3),np.float32); cv2.circle(lay,(int(p[0]),int(p[1])),9,(.35,.45,1.9),-1,cv2.LINE_AA); q_=((u-1.22)%.62)/.62; cv2.circle(lay,(int(p[0]),int(p[1])),int(12+90*q_),(.15*(1-q_),.2*(1-q_),1.1*(1-q_)),3,cv2.LINE_AA)
        N_=int(ss(.25,1.4,u-1.22)*26)
        for i in range(N_):
            if i%2==0: a_=p+(gt-p)*(i/26); b_=p+(gt-p)*((i+1)/26); cv2.line(lay,(int(a_[0]),int(a_[1])),(int(b_[0]),int(b_[1])),(.12,.18,1.0),2,cv2.LINE_AA)
        im+=lay*(.45+.8*a)+cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(W//4,H//4)),(0,0),7),(W,H))*(.8+1.2*a); im+=np.float32([.02,.03,.16])*a*.55*(rr<R0*1.2)[:,:,None]
    # cihaz: metal cerceve + panel, ekran isigiyla aydinlanir
    bz=A('bezel',bezel); gw=(.55+.12*math.sin(t*31)*0+.25*math.exp(-abs(((sw+np.pi/2)%(2*np.pi))-np.pi)*.0)); im=im*bz[1][:,:,None]+bz[0]*(np.float32([.55,1.0,.45])*gw+ (np.float32([.05,.08,.85])*(.6*math.exp(-(((u-1.22)%.62))*2.2)) if on else 0))
    # cam: bombe, tarama cizgisi, yansima
    im*=(1-.10*(np.arange(H)%4<2))[:,None,None]; im+=np.exp(-(((X-300)*.8+(Y-480)*.6)/120)**2)[:,:,None]*np.float32([.028,.026,.020]); k_=1.02+.05*u/3.7; M_=cv2.getRotationMatrix2D((cx,cy),-1.2+r*57,k_); M_[:,2]+=[sx,sy]; im=cv2.warpAffine(im.astype(np.float32),M_,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if u<.10 or (1.20<u<1.30): im=np.roll(im,int(24*math.sin(n*3.1)),1)*1.25
    im*=ss(0,.08,u); return finish(im,n,'neutral',sat=1.05,con=.2,bloom=.75,thr=.32,vig=.8,grain=.07)
def s_radar_ui(fr,t,u,n):
    p,gt,on,_=s1._a['rp']; a=ss(.05,.2,u); put(fr,'KARADENİZ RADAR AĞI',540,424,'mono',32,(130,225,158),a*.85,'c',1.5,8,.7)
    if not on: 
        if int(u*4)%2==0: put(fr,'SİNYAL YOK',540,468,'subb',62,(120,205,148),a,'c',4,8,.7)
    else:
        q=ss(1.22,1.34,u); bl=1. if u>1.9 or int(u*14)%2==0 else .25; rect(fr,p[0]+34,p[1]-78,4,66,(255,70,58),q*bl); put(fr,'KAYIP GEMİ',p[0]+50,p[1]-88,'subb',50,(255,96,82),q*bl,'l',2,8,.85); put(fr,'23 KİŞİ',p[0]+52,p[1]-38,'mono',34,(255,176,166),q*bl,'l',1,8,.85); put(fr,'SİNYAL ALINDI',540,468,'subb',62,(255,84,70),q*bl,'c',4,10,.8)

def bezel():
    X,Y=_grid(W,H); dx,dy=X-540,Y-850; r=np.hypot(dx,dy); R0=470; ang=np.arctan2(dy,dx); br=nsamp(noise(512,1.2,111),W,H,.25,0,0,6.); gr=nsamp(noise(512,2.0,112),W,H,.6,0,0)
    ring=np.clip((r-(R0+42))/2,0,1)*np.clip((R0+96-r)/2,0,1); prof=(r-(R0+42))/54; lit=np.exp(-((prof-.10)/.16)**2)*1.0+np.exp(-((prof-.93)/.06)**2)*.22+.10; kn=.86+.14*np.sign(np.sin(ang*96))*(prof>.55); a=ring*lit*kn*(.85+.10*br)
    pan=np.clip((r-(R0+96))/2,0,1); fall=np.exp(-(r-(R0+96))/170); p=pan*fall*(.20+.035*br+.03*gr); 
    for k in range(8): # vidalar
        q=k*np.pi/4+np.pi/8; sx_,sy_=540+(R0+140)*math.cos(q),850+(R0+140)*math.sin(q); d=np.hypot(X-sx_,Y-sy_); s=np.clip((17-d),0,1); sl=np.abs((X-sx_)*math.cos(q*3)+(Y-sy_)*math.sin(q*3))<2.4; p=p*(1-s)+s*(.30-.012*d+.10*((X-sx_)*-math.cos(q)+(Y-sy_)*-math.sin(q))/17)*(1-.8*sl)*.9; p*=1-.5*np.exp(-((d-19)/3)**2)
    o=np.zeros((H,W,3),np.float32); o+=((a*.62+p)[:,:,None]); keep=1-np.clip((r-(R0+40))/2,0,1); return o.astype(np.float32),keep.astype(np.float32)
# ---- S14: hayalet gemi sisten cikiyor
def ship_cut():
    c=s1.A('gemi',lambda:Clip('gemi')); f=c.f[2]; f=cv2.resize(f,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4); h,w=f.shape[:2]
    y0,y1,x0,x1=int(.395*h),int(.545*h),int(.17*w),int(.90*w); r=f[y0:y1,x0:x1].astype(np.float32)/255; return r
def ship_mask(): # siluet: elle cizilmis savas gemisi profili (yanan gemiyle ayni hatlar)
    s=2; Wd,Hd=1500*s,520*s; m=np.zeros((Hd,Wd),np.uint8); P2=lambda q: np.int32([(x*s,y*s) for x,y in q]); f=lambda q: cv2.fillPoly(m,[P2(q)],255,cv2.LINE_AA)
    f([(18,372),(120,384),(560,392),(1180,390),(1478,366),(1440,418),(1405,452),(90,452),(52,420)])
    f([(420,392),(420,345),(470,345),(470,312),(540,312),(540,270),(566,270),(566,238),(640,238),(640,276),(668,276),(668,330),(700,330),(700,392)]); f([(585,240),(592,96),(604,96),(616,240)]); f([(548,150),(655,150),(655,157),(548,157)]); f([(562,122),(640,122),(640,128),(562,128)]); f([(574,186),(632,186),(632,196),(574,196)])
    f([(760,392),(772,268),(836,262),(846,392)]); f([(900,392),(912,284),(972,278),(982,392)]); f([(1012,392),(1012,340),(1090,340),(1090,392)]); f([(1046,342),(1050,190),(1058,190),(1064,342)]); f([(1020,232),(1088,232),(1088,238),(1020,238)])
    for x,d in ((250,-1),(345,-1),(1165,1),(1265,1)): f([(x-34,390),(x-28,358),(x+28,358),(x+34,390)]); cv2.line(m,(x*s,366*s),((x+d*88)*s,350*s),255,6*s,cv2.LINE_AA)
    for x in range(120,1400,34): cv2.line(m,(x*s,388*s),(x*s,372*s),170,1*s,cv2.LINE_AA)
    for a_,b_ in (((598,100),(250,360)),((598,100),(1050,196)),((1055,194),(1400,372)),((598,128),(420,345))): cv2.line(m,(a_[0]*s,a_[1]*s),(b_[0]*s,b_[1]*s),105,s,cv2.LINE_AA)
    r=np.random.default_rng(3) # yara: govdede yirtik
    q=[(700,452),(712,430),(735,436),(742,404),(770,412),(790,396),(806,420),(836,410),(842,440),(866,452)]; cv2.fillPoly(m,[P2(q)],0,cv2.LINE_AA)
    return cv2.resize(m,(1500,520),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def s_hayalet(t,u,n):
    P_=A('kapat',lambda:Plate('kapat')); k=u/2.3; sx,sy,r=shake(t,7,.6,18); wf,o=water('kapat',.572,t,12,.8); im,d=P_.render(zoom=1.30+.09*k,cx=.50,cy=.60-.01*k,rot=r,sx=sx,sy=sy,ox=lerp(18,-18,k),z=.05*k,f=.3,warp=wf); im=glint(im,o,.35); X,Y=_grid(W,H); hy=905
    L=(im@np.float32([.2,.5,.3]))[:,:,None]; im=L*np.float32([1.25,1.0,.78])*.80
    f1=up(fog(t,W//4,H//4,1.05,22,-3,63)); f2=up(fog(t,W//4,H//4,1.7,-34,-4,71)); f3=up(fog(t,W//4,H//4,.8,46,2,83))
    base=np.clip((hy+50-Y)/120,0,1); gl=np.exp(-(((X-560)/520)**2+((Y-760)/420)**2)); bg=(.055+.21*gl*(.62+.5*f1))[:,:,None]*np.float32([1.22,1.0,.76]); im=im*(1-base[:,:,None])+bg*base[:,:,None]
    zz=A('shipz',lambda:np.load(R+'assets/ship.npz')); m=A('ship',lambda:zz['m'].astype(np.float32)/255); dl=A('shipl',lambda:zz['l'].astype(np.float32)/255); sc=lerp(.50,.66,eio(k*.85+.05)); ro=-1.6+.8*math.sin(t*1.1); M_=cv2.getRotationMatrix2D((900,520),ro,sc); M_[:,2]+=[560+lerp(46,-16,k)+sx-900,hy+8+5*math.sin(t*1.5)+sy-520]; S_=cv2.warpAffine(m,M_,(W,H),flags=cv2.INTER_AREA); DL=cv2.warpAffine(dl,M_,(W,H),flags=cv2.INTER_AREA); S_=cv2.GaussianBlur(S_,(0,0),.8); vis=ss(.05,1.0,u); dn=S_*vis*(.93-.42*np.clip(f2*.9+.35*np.clip((Y-hy+130)/150,0,1),0,1)); im=im*(1-dn[:,:,None])+dn[:,:,None]*(np.float32([.020,.015,.012])+DL[:,:,None]*np.float32([.30,.23,.17]))
    rf=cv2.flip(S_,0); T_=np.float32([[1,0,0],[0,1,2*(hy+10)-H+1]]); rf=cv2.warpAffine(rf,T_,(W,H)); rf=cv2.GaussianBlur(rf,(0,0),sigmaX=5,sigmaY=16); im=im*(1-(rf*vis*.62*(Y>hy))[:,:,None])
    # iceride kor ve tek kirmizi lamba
    lx,ly=M_@np.array([799,112,1.]); on=(u>1.35)*(1. if u>1.62 else (.2+.8*(int(u*30)%3==0))); g=np.exp(-(((X-lx)/9)**2+((Y-ly)/9)**2))*2.4+np.exp(-(((X-lx)/95)**2+((Y-ly)/85)**2))*.42*(.7+.5*f2); im+=(g*on)[:,:,None]*np.float32([.10,.13,1.15])
    ex,ey=M_@np.array([850,440,1.]); ko=np.exp(-(((X-ex)/46)**2+((Y-ey)/17)**2))*(.75+.25*math.sin(t*9)+.2*math.sin(t*23)); im+=(ko*vis*.62)[:,:,None]*np.float32([.05,.26,1.0])
    w=np.exp(-((Y-hy-26)/84)**2)*.62+np.clip((hy-Y)/900,0,1)*.10; a=np.clip(w*(.35+.95*f3),0,.88)[:,:,None]; im=im*(1-a)+a*np.float32([.235,.195,.150])*(.65+.5*f1)[:,:,None]
    im=add(im,em(t,26,91,speed=.6),.55); im*=ss(0,.12,u)*(1-ss(2.12,2.26,u)); return finish(im.astype(np.float32),n,'cold',sat=.92,con=.30,bloom=.55,thr=.42,vig=.85,grain=.075)
# ---- S15a: telefon
def rrect(m,x0,y0,x1,y1,r,v): cv2.rectangle(m,(x0+r,y0),(x1-r,y1),v,-1); cv2.rectangle(m,(x0,y0+r),(x1,y1-r),v,-1); [cv2.circle(m,c,r,v,-1,cv2.LINE_AA) for c in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r))]
def phone_ui(q): # 900x1900 ekran, q: nabiz
    s=np.zeros((1900,900,3),np.uint8); yy=np.linspace(0,1,1900)[:,None,None]; s[:]=(np.array([64,40,22])*(1-yy)+np.array([22,13,9])*yy).astype(np.uint8)
    put(s,'03:58',70,42,'subb',54,(255,255,255),.95); rect(s,742,60,76,34,(255,255,255),.25); rect(s,746,64,24,26,(255,96,82),1.)
    put(s,'gelen arama',450,240,'lab',56,(176,196,210),1.,'c',1); put(s,'OĞLUM',450,318,'subb',210,(255,255,255),1.,'c',2); h=heart(74).astype(np.float32)/255; o=np.zeros((74,74,4),np.float32); o[:,:,2]=h*236; o[:,:,1]=h*52; o[:,:,0]=h*58; o[:,:,3]=h; blit(s,o,413,574)
    for i in range(3):
        a=((q+i/3)%1); lay=s.copy(); cv2.circle(lay,(450,960),int(150+a*230),(120,96,70),5,cv2.LINE_AA); s=cv2.addWeighted(lay,(1-a)*.8,s,1-(1-a)*.8,0)
    cv2.circle(s,(450,960),150,(96,74,54),-1,cv2.LINE_AA); put(s,'O',450,860,'subb',170,(232,240,246),1.,'c')
    for x,c in ((210,(58,58,232)),(690,(94,196,58))): cv2.circle(s,(x,1560),104,c,-1,cv2.LINE_AA)
    t_=np.linspace(0,1,40)
    for x,rot in ((210,2.36),(690,0.)): # ahize
        p=np.array([(-50,16),(-50,-6),(-30,-24),(30,-24),(50,-6),(50,16),(26,16),(22,0),(-22,0),(-26,16)],float)*1.05; R_=np.array([[math.cos(rot),-math.sin(rot)],[math.sin(rot),math.cos(rot)]]) if x==690 else np.eye(2); 
        if x==690: a_=-2.25; R_=np.array([[math.cos(a_),-math.sin(a_)],[math.sin(a_),math.cos(a_)]])
        q_=p@R_.T+[x,1560]; cv2.fillPoly(s,[np.round(q_*8).astype(np.int32)],(255,255,255),cv2.LINE_AA,3)
    put(s,'Reddet',210,1690,'lab',46,(196,208,216),1.,'c'); put(s,'Yanıtla',690,1690,'lab',46,(196,208,216),1.,'c'); return s
def s_telefon(t,u,n):
    buz=1. if (u%1.05)<.62 else 0.; vb=buz*np.array([5*math.sin(t*151),4*math.sin(t*173+1),.10*math.sin(t*139)]); lit=ss(.02,.10,u); scr=phone_ui((t*1.15)%1).astype(np.float32)/255; k=u/1.5
    # dunya: masa duzlemi; telefon hafif perspektif
    cx,cy=500,905; s=.485+.018*k; an=math.radians(-9+1.2*k+vb[2]); ca,sa=math.cos(an),math.sin(an); q=[]
    for x,y in ((0,0),(900,0),(900,1900),(0,1900)): X_=(x-450)*s; Y_=(y-950)*s; X2,Y2=X_*ca-Y_*sa,X_*sa+Y_*ca; z=1+.00034*(-Y2); q.append((cx+X2/z+vb[0],cy+Y2*.93/z+vb[1]))
    q=np.float32(q); M_=cv2.getPerspectiveTransform(np.float32([(0,0),(900,0),(900,1900),(0,1900)]),q); mk=np.zeros((1900,900),np.uint8); rrect(mk,8,8,892,1892,86,255); bd=np.zeros((2000,1000),np.uint8); rrect(bd,14,14,986,1986,128,255); Mb=M_@np.float64([[1,0,-50],[0,1,-50],[0,0,1]])
    SC=cv2.warpPerspective(scr,M_,(W,H),flags=cv2.INTER_AREA); SM=cv2.warpPerspective(mk,M_,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255; BM=cv2.warpPerspective(bd,Mb,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255
    X,Y=_grid(W,H); wd=A('wood',wood); g=cv2.resize(cv2.GaussianBlur(cv2.resize(BM,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),20),(W,H)); g2=cv2.resize(cv2.GaussianBlur(cv2.resize(BM,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),6),(W,H)); im=wd*(g*1.15+g2*.55)[:,:,None]*np.float32([1.05,.86,.66])*lit*.95+wd*.030
    # arka plan: yagmurlu cam bokehi
    b=A('bok',bokeh); hz=np.clip((330-Y)/210,0,1)[:,:,None]; im=im*(1-hz)+(b*(.85+.15*math.sin(t*2)))*hz
    sh=cv2.GaussianBlur(np.roll(BM,14,0),(0,0),12)*.75; im*=(1-sh*(1-BM)*.6)[:,:,None]; ed=np.clip(BM-cv2.erode(BM,np.ones((7,7),np.uint8)),0,1); im=im*(1-BM[:,:,None])+BM[:,:,None]*np.float32([.020,.018,.016])+(ed*(.30+.25*np.clip((X-500)/400,-1,1)))[:,:,None]*np.float32([.55,.46,.36])
    rfl=np.clip(1-np.abs((X*.9+Y*.35-780)/90),0,1)*.045; im=im*(1-SM[:,:,None])+SM[:,:,None]*(SC*1.12*lit+rfl[:,:,None])
    bl=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),5),(W,H)); mb=np.clip((np.abs(Y-940)-520)/420,0,1)[:,:,None]**1.3; im=im*(1-mb)+bl*mb; sx,sy,r=shake(t,5,.6,20); im=cv2.warpAffine(im.astype(np.float32),np.float32([[1,0,sx],[0,1,sy]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return finish(im,n,'cold',sat=1.04,con=.22,bloom=.55,thr=.45,vig=.75,grain=.07)
def wood():
    r=np.random.default_rng(6); X,Y=_grid(W,H); a=nsamp(noise(512,2.8,101),W,H,.10,0,0,8.); b=nsamp(noise(512,1.7,102),W,H,.06,0,0,24.); c=nsamp(noise(512,2.2,103),W,H,.8,0,0); g=.5+.5*np.sin((Y*.055+a*2.6+c*.35)*1.); v=.33+.20*g+.09*b+.05*c; pl=np.abs(((Y+40)/372)%1-.5)*2; v*=1-.65*np.exp(-((1-pl)/.012)**2); return np.clip(v,.02,1)[:,:,None].astype(np.float32)*np.float32([.42,.66,1.0])
def bokeh():
    r=np.random.default_rng(12); im=np.zeros((H,W,3),np.float32)
    for i in range(46):
        x,y=r.random()*W,r.random()*360-20; R_=int(14+r.random()*40); c=[(.10,.42,1.05),(.9,.72,.5),(.12,.55,1.0),(.75,.85,.9)][r.integers(4)]; l=np.zeros((H,W),np.uint8); cv2.circle(l,(int(x),int(y)),R_,255,-1,cv2.LINE_AA); im+=(l.astype(np.float32)/255*(.05+.22*r.random()))[:,:,None]*np.float32(c)
    return cv2.GaussianBlur(im,(0,0),2.5)
# ---- S15b: anne duyuyor
def s_anne2(t,u,n):
    c=s1.A('anne',lambda:Clip('anne')); k=eio(u/2.6); sx,sy,r=shake(t,5,.6,21); im=c.render(1+u*24*.235,zoom=1.62+.34*k,cx=.545,cy=.300-.004*k,rot=r,sx=sx,sy=sy,sharp=.6); fl=.88+.10*math.sin(u*7)+.05*math.sin(u*19); im=im*np.float32([fl*1.05,fl,fl*.94])*.92
    fr=finish(im,n,'cold',sat=.98,con=.34,bloom=.28,vig=.95,grain=.075)
    if t>=64.30: fr[:]=0
    return fr
# ---- S16: kapanis karti
def s_son(t,u,n):
    fg=up(fog(t,W//4,H//4,1.4,16,-8,95)); X,Y=_grid(W,H); a=np.exp(-(((X-150)/520)**2+((Y-900)/560)**2)); b=np.exp(-(((X-930)/520)**2+((Y-900)/560)**2)); p=.75+.25*math.exp(-((u*1.15)%1)*5); im=((a*.16*(.4+fg))[:,:,None]*np.float32([.10,.12,1.0])+(b*.15*(.4+fg))[:,:,None]*np.float32([1.0,.45,.12]))*ss(0,.35,u)*p; im=add(im.astype(np.float32),em(t,60,97,speed=.8),.7*ss(0,.4,u)); return finish(im,n,'neutral',sat=1.05,con=.15,bloom=.5,thr=.4,vig=.7,grain=.07)
def s_son_ui(fr,t,u,n):
    a=ss(.02,.22,u); y=560; put(fr,'BÖLÜM 2’Yİ',540,y,'big',118,(255,255,255),a,'c',3,8,.7); put(fr,'SEN YAZACAKSIN',540,y+118,'big',118,(255,255,255),a,'c',3,8,.7)
    for i,(l,tt,c,x) in enumerate((('A','KAPAT',(226,48,42),90),('B','AÇ',(36,104,196),560))):
        q=eo((u-.22-.10*i)/.28); 
        if q<=0: continue
        yy=890+40*(1-q); rect(fr,x,yy,430,176,c,q*.96); put(fr,l,x+76,yy-14,'big',180,(255,255,255),q,'c'); put(fr,tt,x+146,yy+30,'big',108,(255,255,255),q,'l',1)
    q=ss(.55,.75,u); put(fr,'YORUMA  A  YA DA  B  YAZ',540,1140,'subb',66,(255,255,255),q,'c',2.5,6,.7); s_=max(0,int(86399-(u-.7)*7)); put(fr,'KARAR SÜRESİ  %02d:%02d:%02d'%(s_//3600,s_//60%60,s_%60),540,1236,'mono',42,(255,120,104),q,'c',1,6,.7)
