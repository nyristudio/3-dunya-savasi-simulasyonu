import sys; sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/b3']
from film3 import *
from fx import _grid
im=yariyuz(0.,0.,(1.08,1.14),.90,-176); Y=_grid(W,H)[1]; k=np.clip((Y-985)/230,0,1)[:,:,None]; im=im*(1-.90*k); fr=finish(im,7,'neutral',sat=1.06,con=.22,bloom=.28,thr=.7,vig=.45,grain=.03)
y=satir(fr,'BİRİ OĞLU',1010,800,W_,1.,1.,.9); y=satir(fr,'BİRİ DEĞİL',y+62,800,RD,1.,1.,.9)
rect(fr,140,y+44,800,5,KR,1.); put(fr,"TÜRKİYE'Yİ SEN YÖNETİYORSUN",540,y+60,'subb',62,W_,1.,'c',2,8,.8); put(fr,'3. BÖLÜM',540,y+134,'subb',50,AC,1.,'c',4,8,.8); print('alt',y+190)
cv2.imwrite('/home/claude/ww3/b3/kapak.jpg',fr,[1,95]); s=cv2.resize(fr,(540,960),interpolation=cv2.INTER_AREA); cv2.rectangle(s,(0,120),(539,839),(0,255,255),1); cv2.imwrite('/home/claude/ww3/b3/bak/kapak_k.jpg',s,[1,92])
