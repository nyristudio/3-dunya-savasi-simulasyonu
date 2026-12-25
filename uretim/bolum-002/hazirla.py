import sys,os; os.chdir('/home/claude/ww3'); sys.path.insert(0,'/home/claude/ww3/engine')
import cv2,numpy as np,torch
from torch.jit._serialization import load as _yukle; torch.jit.load=_yukle
import prep
J=[cv2.IMWRITE_JPEG_QUALITY,99]; A='b2/assets/'
def cover(im,ar=1080/1920):   # 9:16'ya tam otur
    h,w=im.shape[:2]; W2=int(round(h*ar)); x=(w-W2)//2; return im[:,x:x+W2] if W2<=w else im
for k in ('hayalet','liman','kapi'): cv2.imwrite(f'assets/b2_{k}.jpg',cover(cv2.imread(A+k+'.png')),J)
l=cv2.imread(A+'liderler.png'); o=cv2.imread(A+'ogul.png')
cv2.imwrite('assets/b2_abd.jpg',l[2:658],J); cv2.imwrite('assets/b2_rus.jpg',l[684:1342],J); cv2.imwrite('assets/b2_foto.jpg',o[2:668],J); cv2.imwrite('assets/b2_mercek.jpg',o[674:1342],J)
# limandaki adam: kisa siyah sac
u=prep.upscale(cv2.imread('assets/b2_liman.jpg')); k=u.shape[1]/756; ox=(768-756)//2
def P(x,y): return int((x-ox)*k),int(y*k)
m=np.zeros(u.shape[:2],np.float32); cx,cy=P(521,803); cv2.ellipse(m,(cx,cy),(int(12.2*k),int(10.5*k)),0,180,360,1,-1,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),2.2)[:,:,None]*.93
r=np.random.default_rng(1).normal(0,5,u.shape[:2]+(1,)); u=np.clip(u*(1-m)+(np.float32([20,25,17])+r)*m,0,255).astype(np.uint8); cv2.imwrite('assets/b2_liman.jpg',u,J)
# adamsiz liman: adam ve golgesi silinir
M=np.zeros(u.shape[:2],np.uint8); a,b=P(462,782),P(600,1330); cv2.rectangle(M,P(464,784),P(576,1046),255,-1); cv2.fillPoly(M,[np.int32([P(466,1030),P(545,1030),P(606,1230),P(560,1335),P(480,1330),P(462,1150)])],255); M=cv2.dilate(M,np.ones((9,9),np.uint8))
x0,y0,x1,y1=a[0]-260,a[1]-260,min(u.shape[1],b[0]+300),u.shape[0]; c=u[y0:y1,x0:x1]; mm=M[y0:y1,x0:x1]
q=cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); z=prep.lama(q,cv2.resize(mm,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_NEAREST)); z=cv2.resize(z,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
g=np.random.default_rng(2).normal(0,1,c.shape[:2]).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.1)[:,:,None]*22; s=cv2.GaussianBlur(mm,(0,0),7).astype(np.float32)[:,:,None]/255
e=u.copy(); e[y0:y1,x0:x1]=np.clip(c*(1-s)+(z+g*.55)*s,0,255).astype(np.uint8); cv2.imwrite('assets/b2_limanbos_u.png',e); print('liman tamam',flush=True)
for n in ('b2_liman','b2_hayalet','b2_kapi','b2_abd','b2_rus','b2_mercek','b2_foto'): prep.prep(n)
z=np.load('assets/b2_liman_d.npz'); 
