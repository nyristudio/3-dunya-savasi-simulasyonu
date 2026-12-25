import sys; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b2']
from film2 import *
from fx import _grid
t=.30; P_=A('b2_hayalet',lambda:None); wf,o=water('b2_hayalet',.70,t,8.,.8)
im,d=P_.render(zoom=1.16,cx=.505,cy=.565,z=.03,f=.2,warp=wf); im=glint(im,o,.22); f1=up(fog(t,W//4,H//4,1.05,26,-4,63)); f2=up(fog(t,W//4,H//4,1.8,-38,-3,71)); Y=P_.my/P_.h; w=np.exp(-((Y-.66)/.13)**2)*.50+np.clip((.70-Y)/.5,0,1)*.16; a=np.clip(w*(.25+.9*f2)*(.65+.5*f1),0,.8)[:,:,None]; im=im*(1-a)+a*np.float32([.33,.335,.275])
lx,ly=.5135*P_.w,.4405*P_.h; q=(P_.mx-lx)**2+(P_.my-ly)**2; g=np.exp(-q/9**2)*2.4+np.exp(-q/125**2)*.75; im+=g[:,:,None]*np.float32([.10,.10,1.2])
Yg=_grid(W,H)[1]; k=np.clip((Yg-930)/420,0,1)[:,:,None]; im=im*(1-.90*k)
fr=finish(im*np.float32([1.02,1.,.96]),7,'cold',sat=1.08,con=.28,bloom=.55,thr=.5,vig=.55,grain=.03)
y=satir(fr,'23 GİTTİ',984,800,W_,1.,1.,.9); y=satir(fr,'24 DÖNDÜ',y+62,800,RD,1.,1.,.9)
rect(fr,140,y+48,800,5,KR,1.); put(fr,"TÜRKİYE'Yİ SEN YÖNETİYORSUN",540,y+66,'subb',62,W_,1.,'c',2,8,.8); put(fr,'2. BÖLÜM',540,y+142,'subb',50,AC,1.,'c',4,8,.8)
cv2.imwrite('/home/claude/ww3/b2/kapak.png',fr); cv2.imwrite('/home/claude/ww3/b2/kapak.jpg',fr,[1,95]); print(y)
s=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA); cv2.rectangle(s,(0,120),(539,839),(0,255,255),1); cv2.imwrite('/home/claude/ww3/b2/bak/kapak_k.jpg',s,[1,92])
