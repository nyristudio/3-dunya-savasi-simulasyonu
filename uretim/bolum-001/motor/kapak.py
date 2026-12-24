import sys; sys.path.insert(0,'/home/claude/ww3/engine'); from fx import *; import shots4 as s4
c=dict(zoom=1.26,cx=.5,cy=.462); a,_=Plate('dede').render(**c); b,_=Plate('asker').render(zoom=1.26*1.02,cx=.5,cy=.4+(.462-.4)*.98); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
L=a@np.float32([.2,.5,.3]); old=(np.clip((L-.03)*1.02,0,1.2))[:,:,None]*np.float32([.66,.86,1.0]); xx=np.clip(X/W-.45,0,1); b=b*(1+(.5*xx)[:,:,None]*np.float32([.25,.6,1.35])); rain(b,3.2,230,3,.085,.10)
e=540+14*np.sin(Y*.021)+9*np.sin(Y*.053+1)+5*np.sin(Y*.13); m=np.clip((X-e)/3+.5,0,1)[:,:,None]; im=old*(1-m)+b*m
g=np.exp(-((X-e)/5)**2)+.42*np.exp(-((X-e)/34)**2); im+=g[:,:,None]*np.float32([.10,.42,1.25])*1.25; em=np.zeros((H,W,3),np.float32); embers(em,1.3,120,7,area=(330,760,200,1700),size=1.3); im+=em
gr=np.clip((Y-960)/420,0,1)**1.1; im=im*(1-.86*gr[:,:,None]); fr=finish(im.astype(np.float32),5,'teal',sat=1.06,con=.30,bloom=.5,vig=.75,grain=.05)
put(fr,'1915',60,470,'big',96,(244,226,190),.95,'l',2,10,.8); put(fr,'BUGÜN',1020,470,'big',96,(255,255,255),.95,'r',2,10,.8)
T=s4.title_mask(); h=T.shape[0]; s=.86; T=cv2.resize(T,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)/255; h,w=T.shape; o=np.zeros((h+80,w+80,4),np.float32); p=np.pad(T,40); sh=np.clip(cv2.GaussianBlur(p,(0,0),14)*1.6,0,1)*.9; yy=np.linspace(0,1,h+80)[:,None]
for k,cc in enumerate(((210,238,255),(200,232,255),(255,255,255))): o[:,:,k]=p*(cc[0]*(1-yy*.25) if 0 else 255*(1-.18*yy))
o[:,:,3]=p+sh*(1-p); blit(fr,o,540-(w+80)/2,1004-40)
rect(fr,140,1540,800,4,(235,60,50),1); put(fr,"TÜRKİYE'Yİ SEN YÖNETİYORSUN",540,1556,'subb',60,(255,255,255),1,'c',2.5,8,.8); put(fr,'1. BÖLÜM',540,1628,'subb',46,(255,206,120),1,'c',4,8,.8)
cv2.imwrite('/home/claude/repo/videolar/001-03-47/kapak.jpg',fr,[cv2.IMWRITE_JPEG_QUALITY,93]); cv2.imwrite('test/kapak.jpg',cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA))
