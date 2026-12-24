import sys; sys.path.insert(0,'/home/claude/ww3/engine'); import cv2,numpy as np,torch; import prep; torch.set_grad_enabled(False)
u=cv2.imread('assets/ac_u.png'); m=np.zeros(u.shape[:2],np.uint8)
for x,y,w,h in [(75,60,66,42),(153,100,66,48),(260,195,32,16),(183,262,70,40),(98,290,60,46),(152,292,66,24),(128,365,60,46),(208,370,68,38),(428,226,68,34),(447,258,60,24),(425,382,56,48),(370,435,70,34),(985,407,50,24),(957,447,60,36),(37,297,24,12)]:
    cv2.ellipse(m,(int(x*1.35),int(1330+y*1.35)),(int(w*.5*1.35)+7,int(h*.5*1.35)+7),0,0,360,255,-1)
y0,y1=1300,2020; c=u[y0:y1]; r=prep.lama(c,m[y0:y1]); s=cv2.GaussianBlur(m[y0:y1],(0,0),3).astype(np.float32)[:,:,None]/255; u[y0:y1]=(c*(1-s)+r*s).astype(np.uint8); cv2.imwrite('assets/ac2.jpg',u,[cv2.IMWRITE_JPEG_QUALITY,97])
