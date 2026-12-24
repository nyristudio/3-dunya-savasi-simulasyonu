import sys; sys.path.insert(0,'/home/claude/ww3/engine'); import cv2,numpy as np
import prep
cap=cv2.VideoCapture('assets/gemi.mp4'); fs=[cap.read()[1] for _ in range(12)]; f=np.median(np.stack(fs[2:7]),0).astype(np.uint8); h,w=f.shape[:2]
y0,y1,x0,x1=int(.40*h),int(.555*h),int(.13*w),int(.93*w); c=f[y0:y1,x0:x1]; u=prep.upscale(c,W=c.shape[1]*3,mix=.8); cv2.imwrite('test/ship0.jpg',u); print(u.shape)
