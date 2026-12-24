from fx import *
from fx import _grid,_noise
_a={}
def A(k,fn):
    if k not in _a: _a[k]=fn()
    return _a[k]
def em(t,n,seed,**k):
    e=np.zeros((H,W,3),np.float32); embers(e,t,n,seed,**k); return e
# ---- S8: BASLIK
def title_mask():
    o=[]; y=0
    for s_ in ('3. DÜNYA','SAVAŞI'):
        z=300
        for _ in range(12):
            f=ImageFont.truetype(R+FN['big'],int(z)); f.set_variation_by_axes([900]); w=f.getlength(s_)+3*(len(s_)-1); z*=900/w
            if abs(900/w-1)<.004: break
        im=Image.new('L',(1080,int(z*1.4)),0); d=ImageDraw.Draw(im); x=(1080-(f.getlength(s_)+3*(len(s_)-1)))/2
        for c in s_: d.text((x,0),c,fill=255,font=f); x+=f.getlength(c)+3
        a=np.asarray(im); ys=np.where(a.max(1)>40)[0]; o.append(a[max(0,ys[0]-6):ys[-1]+6])
    h=o[0].shape[0]+34+o[1].shape[0]; m=np.zeros((h,1080),np.uint8); m[:o[0].shape[0]]=o[0]; m[-o[1].shape[0]:]=o[1]; return m
def s_baslik(t,u,n):
    import shots1 as s1
    c=s1.A('gemi',lambda:Clip('gemi')); sx,sy,r=shake(t,7,.8,5); h=hit(t,21.60,46,4.6,10)
    im=c.render(45+u*24*.36,zoom=2.35+.18*u,cx=.60,cy=.375,rot=r+h[2],sx=sx+h[0],sy=sy+h[1],sharp=0); im=cv2.GaussianBlur(im,(0,0),9)
    im=im*np.float32([.55,.62,.80])*(.70-.10*ss(.2,1.,u)); fg=up(fog(t,W//4,H//4,1.5,26,-14,5)); im=im*(1-.45*fg[:,:,None])
    im=add(im,em(t,150,31,speed=2.0,size=1.35),1.15)
    m=A('tm',title_mask); mh=m.shape[0]
    k=clamp(u/.20); z=lerp(2.1,1.,k**2.2) if u<.20 else 1.+.045*(u-.2)/2.9; al=ss(0,.10,u)
    M=np.float32([[z,0,W/2-540*z+h[0]*.6],[0,z,770-mh/2*z+h[1]*.6]]); T=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255
    if u<.22: T=cv2.GaussianBlur(T,(0,0),1+14*(1-k))
    tx=A('tt',lambda:up(np.clip(.5+.22*nsamp(noise(512,2.3,41),W//2,H//2,.9,0,0)+.13*nsamp(noise(512,1.4,42),W//2,H//2,2.2,0,0),0,1)))
    yy=np.clip((np.arange(H,dtype=np.float32)-(770-mh/2))/mh,0,1)[:,None]; g=(1.0-.42*yy)*(.62+.62*tx)
    sw=np.exp(-((_grid(W,H)[0]*1.+_grid(W,H)[1]*.35-(-300+u*900))/95)**2)*1.3  # isik suzulmesi
    heat=math.exp(-max(0,u-.2)*1.35); col=np.float32([.80,.90,.98])*(1-heat)+np.float32([.30,.78,1.35])*heat*1.5
    glow=cv2.resize(cv2.GaussianBlur(cv2.resize(T,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); im=im*(1-.55*np.clip(glow*1.3,0,1)[:,:,None])+glow[:,:,None]*np.float32([.05,.22,.85])*(.25+1.1*heat)
    ed=np.clip(T-cv2.erode(T,np.ones((5,5),np.uint8)),0,1); a_=(T*al)[:,:,None]; im=im*(1-a_)+a_*((g*(1+sw))[:,:,None]*col)+(ed*al)[:,:,None]*np.float32([.35,.62,.95])*(.35+.9*heat)
    im+=np.float32([.75,.9,1.1])*math.exp(-abs(u-.20)*15)*(u>.12)*.95+np.float32([.4,.7,1.1])*math.exp(-u*16)*1.2
    o=ss(2.86,3.05,u); im=im*(1-.5*o)+np.float32([.25,.62,1.2])*o**2*1.1
    return finish(im,n,'warm',sat=1.05,con=.28,bloom=.55,thr=.6,vig=.7,streak=.7)
def s_baslik_ui(fr,t,u,n):
    a=ss(1.25,1.7,u)*(1-ss(2.8,3.0,u)); y=770+A('tm',title_mask).shape[0]/2+44
    if a>0: w=lerp(80,430,eo((u-1.2)/.7)); rect(fr,540-w,y,2*w,3,(235,60,50),a*.95); put(fr,"TÜRKİYE'Yİ SEN YÖNETİYORSUN",540,y+22,'subb',56,(255,255,255),a,'c',lerp(9,3.2,eo((u-1.2)/1.1)).__round__(1),10,.8)
# ---- S9: 1915 -> bugun
def cam9(t): k=eio((t-24.3)/6.4); return dict(zoom=1.05+.42*k,cx=.5,cy=.47-.075*k)
def old(im,t,n):
    q=int(t*16); r=np.random.default_rng(q*13+5); L=im@np.float32([.2,.5,.3]); L=np.clip((L-.03)*1.06,0,1.2); fl=1+.10*(r.random()-.5)+.05*math.sin(t*31); o=(L*fl)[:,:,None]*np.float32([.70,.88,1.0])
    x=np.zeros((H//2,W//2),np.float32)
    for i in range(r.integers(1,4)): X=r.integers(0,W//2); y0,y1=sorted(r.integers(0,H//2,2)); cv2.line(x,(int(X),int(y0)),(int(X+r.integers(-3,4)),int(y1)),float(r.choice([-.35,.4])),1,cv2.LINE_AA)
    for i in range(r.integers(5,16)): cv2.circle(x,(int(r.integers(W//2)),int(r.integers(H//2))),int(r.integers(1,4 if r.random()<.93 else 9)),float(r.choice([-.6,.55])),-1,cv2.LINE_AA)
    x=cv2.GaussianBlur(x,(0,0),.7); o=o+up(x)[:,:,None]*np.float32([.8,.92,1.])*.6
    b=up(np.clip(nsamp(noise(512,2.6,77),W//8,H//8,3.,r.integers(512),r.integers(512))*.035,-.09,.09)); return np.clip(o+b[:,:,None],0,2)
def p9(name,t,c,sc=1.,q=0): 
    P_=A(name,lambda:Plate(name)); sx,sy,r=shake(t,6,.55,7); return P_.render(zoom=c['zoom']/sc,cx=.5+(c['cx']-.5),cy=.4+(c['cy']-.4)/sc*1. if sc!=1 else c['cy'],rot=r,sx=sx,sy=sy,ox=26*math.sin((t-26.5)*.42),oy=5,z=.10*eio((t-24.3)/6.4),f=.55,thick=.2)
def s_dede(t,u,n):
    tq=math.floor(t*16)/16 if t<27.9 else t; g=np.random.default_rng(int(t*12)); c=cam9(tq); im,d=p9('dede',tq,c); im=np.roll(im,(int(g.integers(-2,3)),int(g.integers(-2,3))),(0,1))
    fg=up(fog(t,W//4,H//4,1.3,34,-6,17)); w=np.clip((.42-d)/.3,0,1); im=im*(1-(w*fg*.45)[:,:,None])+(w*fg*.45)[:,:,None]*.72
    f=0
    for a0 in (25.35,26.9,27.45): f+=math.exp(-abs(t-a0)*10)*(t>a0-.05)
    im=im*(1+(.55*f*np.clip(.8-d,0,1))[:,:,None]); im=old(im,t,n)
    x=ss(27.88,28.24,t)
    if x>0: b=modern(t,n); im=im*(1-x)+b*x; im+=np.float32([1.,.95,.85])*math.exp(-abs(t-28.10)*20)*.55
    lk=ss(0,.45,u); im=im*lk+(1-lk)*np.float32([.18,.50,1.05])*(.9 if u<.4 else 0)*(1-lk)
    return finish(im,n,'neutral' if x<.5 else 'teal',sat=lerp(1.,1.05,x),con=.26,bloom=.3,vig=lerp(1.15,.7,x),grain=lerp(.115,.06,x))
def modern(t,n):
    c=cam9(t); im,d=p9('asker',t,c,sc=1/1.02); fk=.86+.14*math.sin(t*13)+.10*math.sin(t*29+1); xx=np.linspace(0,1,W,dtype=np.float32)[None,:]; im=im*(1+(.42*fk*np.clip(xx-.45,0,1))[:,:,None]*np.float32([.25,.6,1.35])); l=0
    for a0 in (28.12,28.95,29.12): l+=math.exp(-abs(t-a0)*13)*(t>a0-.04)
    im=im*(1+(l*np.float32([.95,.8,.62])*.75)); fg=up(fog(t,W//4,H//4,1.3,30,0,19)); w=np.clip((.40-d)/.3,0,1); im=im*(1-(w*fg*.35)[:,:,None])+(w*fg*.35)[:,:,None]*np.float32([.24,.19,.14])
    rain(im,t,230,3,.085,.10); rain(im,t,60,4,.16,.12,3400,120); return im
def s_asker(t,u,n): return finish(modern(t,n),n,'teal',sat=1.06,con=.28,bloom=.35,vig=.7,grain=.06)
def cap(fr,x,y,big,small,a,col=(255,255,255),bs=92): # yer/zaman kunyesi
    if a<=0: return
    rect(fr,x,y+8,5,bs*1.02+36,(226,48,42),a); put(fr,big,x+24,y-6,'big',bs,col,a,'l',2,10,.8); put(fr,small,x+26,y+bs*1.02+2,'lab',36,(205,215,222),a,'l',3,8,.8)
def s_dede_ui(fr,t,u,n): cap(fr,80,1135,'1915','ÇANAKKALE',ss(.35,.7,u)*(1-ss(3.35,3.6,u)))
def s_asker_ui(fr,t,u,n): cap(fr,80,1135,'BUGÜN','İSTANBUL BOĞAZI',ss(.12,.3,u)*(1-ss(1.95,2.12,u)))
# ---- S10: komuta merkezi
def haze(im,t,d,k=.16):
    fg=up(fog(t,W//4,H//4,1.7,7,-5,23)); X,Y=_grid(W,H); L=im@np.float32([.2,.5,.3]); return im+(fg*np.clip(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),16).repeat(4,0).repeat(4,1),0,1)*k)[:,:,None]*np.float32([1.05,1.,.92])
def s_masa1(t,u,n):
    P_=A('masa',lambda:Plate('masa')); c=A('masac',lambda:Clip('masa')); k=eio(u/2.75); sx,sy,r=shake(t,5*(1-k),.5,9); x=ss(2.72,2.95,u)
    im=0
    if x<1:
        im,d=P_.render(zoom=lerp(2.05,1.0,k),cx=.5,cy=lerp(.262,.5,k),rot=r,sx=sx,sy=sy,z=.16*(1-k),oy=-60*(1-k)*k*2,f=.05,thick=.25)
        fl=.0 if u<.12 else 1. if u>.42 else (.35 if int(u*40)%3 else 1.); im=im*fl; im=haze(im,t,d)
    if x>0: v=c.render((u-2.72)*24*.86,sharp=.45); im=im*(1-x)+v*x if x<1 else v
    return finish(im,n,'cold',sat=1.02,con=.24,bloom=.42,thr=.5,vig=.6)
def s_masa1_ui(fr,t,u,n):
    a=ss(.32,.55,u)*(1-ss(2.75,3.0,u)); m=int(round(60*eo((u-.35)/1.9,2)))
    cap(fr,80,372,'ANKARA','KOMUTA MERKEZİ  ·  −%d METRE'%m,a)
def s_koltuk(t,u,n):
    P_=A('masa',lambda:Plate('masa')); k=u/1.3; sx,sy,r=shake(t,3,.5,10); im,d=P_.render(zoom=2.75+.22*k,cx=.5,cy=.572,rot=r,sx=sx,sy=sy,z=.03*k,f=.05,thick=.25); im=haze(im,t,d,.22)
    X,Y=_grid(W,H); v=np.exp(-(((X-540)/430)**2+((Y-930)/760)**2)); im=im*(.45+.95*v)[:,:,None]; return finish(im,n,'cold',sat=1.,con=.28,bloom=.45,thr=.45,vig=.8)
def s_masa2(t,u,n):
    c=A('masac',lambda:Clip('masa')); k=eio(u/2.9); sx,sy,r=shake(t,4,.5,11); im=c.render(min(95,28+u*24),zoom=1.0+.075*k,cx=.5,cy=.5+.012*k,rot=r,sx=sx,sy=sy,sharp=.5); return finish(im,n,'cold',sat=1.02,con=.26,bloom=.4,thr=.5,vig=.65)
