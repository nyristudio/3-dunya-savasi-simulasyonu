import sys,os; os.chdir('/home/claude/ww3'); sys.path.insert(0,'/home/claude/ww3/engine')
import cv2,numpy as np,torch
from torch.jit._serialization import load as _yukle; torch.jit.load=_yukle
import prep
J=[cv2.IMWRITE_JPEG_QUALITY,99]; im=cv2.imread('b2/assets/liman.png'); im=im[:,6:762]
u=prep.upscale(im,mix=.16); k=u.shape[1]/756; ox=6; P=lambda x,y:(int((x-ox)*k),int(y*k)); g=np.random.default_rng(3).normal(0,1,u.shape[:2]).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.9)[:,:,None]
# yuz golgede kalsin, sac kisa siyah
f=np.zeros(u.shape[:2],np.float32); cv2.ellipse(f,P(521,812),(int(15*k),int(21*k)),0,0,360,1,-1,cv2.LINE_AA); f=cv2.GaussianBlur(f,(0,0),5)[:,:,None]*.80; u=u*(1-f)+(u*.20+np.float32([5,8,5]))*f
m=np.zeros(u.shape[:2],np.float32); cv2.ellipse(m,P(521,805),(int(12.6*k),int(12.4*k)),0,180,360,1,-1,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),2.4)[:,:,None]*.95; u=np.clip(u*(1-m)+(np.float32([11,15,10])+g*3)*m,0,255).astype(np.uint8); cv2.imwrite('assets/b2_liman.jpg',u,J)
M=np.zeros(u.shape[:2],np.uint8); cv2.rectangle(M,P(464,782),P(576,1046),255,-1); cv2.fillPoly(M,[np.int32([P(466,1030),P(545,1030),P(606,1230),P(560,1335),P(480,1330),P(462,1150)])],255); M=cv2.dilate(M,np.ones((9,9),np.uint8))
a,b=P(462,782),P(600,1330); x0,y0,x1,y1=a[0]-260,a[1]-260,min(u.shape[1],b[0]+300),u.shape[0]; c=u[y0:y1,x0:x1]; mm=M[y0:y1,x0:x1]
q=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); z=prep.lama(q,cv2.resize(mm,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_NEAREST)); z=cv2.resize(z,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); s=cv2.GaussianBlur(mm,(0,0),7).astype(np.float32)[:,:,None]/255
e=u.copy(); e[y0:y1,x0:x1]=np.clip(c*(1-s)+(z+g[y0:y1,x0:x1]*9)*s,0,255).astype(np.uint8); cv2.imwrite('assets/b2_limanbos_u.png',e)
prep.prep('b2_liman')
