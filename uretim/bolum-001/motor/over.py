# altyazi + ust gosterge
from fx import *
from tl import S,END
W_=(255,255,255); AC=(255,206,120); RD=(255,96,82)
# (bas, son, y, [satir: [(kelime, an, renk)]], italik)
def L(a,b,*rows,y=1440,it=False,sz=66): return dict(a=a,b=b,y=y,rows=rows,it=it,sz=sz)
SUB=[
 L(.20,2.96,[('“Anne…',.20,W_),('hakkını',1.12,W_),('helal',2.02,AC),('et.”',2.44,AC)],y=1470,it=True,sz=74),
 L(5.50,7.86,[("Karadeniz'de",5.53,W_),('bir',6.37,W_),('Türk',6.57,AC),('gemisi',6.87,AC),('sustu.',7.29,W_)]),
 L(8.02,10.72,[('İçinde',8.05,W_),('23',8.77,AC),('evladımız',9.37,AC),('vardı.',10.17,W_)],y=1446),
 L(11.12,12.36,[('Aynı',11.15,W_),('dakika…',11.61,W_)]),
 L(12.40,14.45,[('dünyanın',12.45,W_),('ışıkları',13.25,AC),('söndü.',13.81,AC)]),
 L(14.60,16.76,[('Kuzey',14.60,RD),('ve',15.19,W_),('Batı',15.29,(120,190,255)),('birbirini',15.69,W_),('suçladı.',16.35,W_)]),
 L(16.80,19.80,[('İki',16.90,W_),('donanma,',17.71,W_),('aynı',18.27,W_),('kapıya',18.81,AC),('dayandı.',19.21,W_)]),
 L(24.62,27.24,[('Dedelerimiz',24.67,AC),('bu',25.53,W_),('kapıyı',25.71,W_)],[('bir',26.09,W_),('kez',26.27,W_),('kapattı.',26.53,W_)],y=1398),
 L(27.28,28.20,[('Canlarıyla.',27.31,AC)],sz=80),
 L(28.50,30.25,[('Şimdi',28.53,W_),('sıra',29.11,W_),('sende.',29.71,AC)],sz=80),
 L(33.28,34.33,[('Herkes',33.33,W_),('masada.',33.69,W_)]),
 L(34.42,35.62,[('Tek',34.53,W_),('bir',34.67,W_),('koltuk',34.81,AC),('boş.',35.19,AC)]),
 L(35.74,38.35,[('Çünkü',35.79,W_),('o',36.29,W_),('koltuk…',36.57,W_),('senin.',37.11,AC)],sz=80),
 L(39.80,42.55,[('İki',39.85,W_),('süper',40.47,AC),('güce',40.91,AC),('karşı',41.15,W_),('tek',41.43,W_),('başınasın.',41.73,W_)],y=1376),
 L(43.60,45.05,[('Müttefikin',43.65,AC),('olur.',44.65,W_)],y=1376),
 L(45.10,47.95,[('Ama',45.13,W_),('savaş,',45.59,W_)],[("İstanbul'un",46.09,AC),('ortasından',46.91,W_),('geçer.',47.43,W_)],y=1360),
 L(55.50,58.25,[('Batan',55.54,W_),('gemi…',55.98,W_),('az',56.34,W_),('önce',56.70,W_)],[('radarda',56.92,W_),('yeniden',57.34,RD),('belirdi.',57.76,RD)],y=1440),
 L(58.60,60.45,[('Rotası:',58.65,W_),('İSTANBUL',59.45,RD)],y=1420,sz=84),
 L(62.05,64.30,[('“Anne…',62.09,W_),('ben',63.35,AC),('geldim.”',63.81,AC)],y=1440,it=True,sz=80)]
def subs(fr,t):
    for s in SUB:
        if not s['a']<=t<s['b']: continue
        k='it' if s['it'] else 'sub'; f=font(k,s['sz']); sp=f.getlength(' ')*1.05; o=1-ss(s['b']-.10,s['b'],t); y=s['y']
        for r in s['rows']:
            ws=[f.getlength(w) for w,_,_ in r]; x=540-(sum(ws)+sp*(len(r)-1))/2
            for (w,a,c),wd in zip(r,ws):
                q=ss(a-.05,a+.10,t); put(fr,w,x,y+8*(1-q),k,s['sz'],c,q*o,'l',0,9,.92); x+=wd+sp
            y+=int(s['sz']*1.16)
def hud(fr,t,n):
    a=ss(0,.2,t)*.92 if t<S['son'][0] else .92
    if S['baslik'][0]<=t<S['baslik'][1]: a*=.0+1*ss(1.0,1.5,t-S['baslik'][0])
    b=.45+.55*((t*1.0)%1<.55); o=np.zeros((20,20,4),np.float32); yy,xx=np.mgrid[0:20,0:20]; m=np.clip(8.5-np.hypot(xx-9.5,yy-9.5),0,1).astype(np.float32); o[:,:,2]=m*236; o[:,:,1]=m*54; o[:,:,0]=m*48; o[:,:,3]=m; blit(fr,o,62,269,a*b)
    put(fr,'SİMÜLASYON',92,258,'subb',33,(255,255,255),a*.9,'l',3,5,.7); put(fr,'KOMUTA SENDE  ·  1. BÖLÜM',1018,258,'lab',33,(235,240,244),a*.82,'r',2,5,.7)
