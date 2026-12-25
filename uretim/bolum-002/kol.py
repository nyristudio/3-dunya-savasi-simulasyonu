# kapi kolu ayri katman: kol ve golgesi silinmis kapi + dondurulebilir kol
import sys,os; os.chdir('/home/claude/ww3'); sys.path.insert(0,'/home/claude/ww3/engine')
import cv2,numpy as np,torch
from torch.jit._serialization import load as _y; torch.jit.load=_y
import prep
u=cv2.imread('assets/b2_kapi_u.png'); X=lambda x:324+x/1.25; Y=lambda y:1152+y/1.25; P=lambda q:np.int32([(round(X(x)*8),round(Y(y)*8)) for x,y in q])
kolp=[(150,484),(163,482),(182,485),(204,492),(232,501),(262,507),(280,512),(284,520),(279,529),(262,530),(238,525),(210,513),(186,503),(168,500),(152,499)]
m=np.zeros(u.shape[:2],np.uint8); cv2.fillPoly(m,[P(kolp)],255,cv2.LINE_AA,3)
g=np.zeros_like(m); cv2.fillPoly(g,[P([(198,566),(236,560),(276,563),(281,582),(274,604),(236,602),(204,606)])],255,cv2.LINE_AA,3)
M=cv2.dilate(cv2.max(m,g),np.ones((9,9),np.uint8)); x0,x1,y0,y1=330,720,1360,1760; c=u[y0:y1,x0:x1]; z=prep.lama(c,M[y0:y1,x0:x1]); s=cv2.GaussianBlur(M[y0:y1,x0:x1],(0,0),2.5).astype(np.float32)[:,:,None]/255
r=np.random.default_rng(1).normal(0,2.2,c.shape); b=u.copy(); b[y0:y1,x0:x1]=np.clip(c*(1-s)+(z+r)*s,0,255).astype(np.uint8)
np.savez('b2/kol.npz',b=b[1000:2200,200:900],kol=u[1000:2200,200:900],a=cv2.GaussianBlur(m,(0,0),.8)[1000:2200,200:900],piv=np.float32([X(171)-200,Y(491)-1000]))
v=cv2.convertScaleAbs(np.hstack([u[y0:y1,x0:x1],b[y0:y1,x0:x1]]),alpha=2.2); cv2.imwrite('b2/bak/kol.jpg',v)
