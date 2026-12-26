# 3. bolum resimleri: ev (anne + sirt), resim (iki yarim fotograf), yuz (kapidaki adam yakin), yarim (iki yuz yan yana)
import sys,os; os.chdir('/home/claude/ww3'); sys.path.insert(0,'/home/claude/ww3/engine')
import cv2,numpy as np,torch
from torch.jit._serialization import load as _y; torch.jit.load=_y
import prep
J=[cv2.IMWRITE_JPEG_QUALITY,99]; e=cv2.imread('b3/assets/ev.png'); o=cv2.imread('b2/assets/ogul.png')
cv2.imwrite('assets/b3_ev.jpg',e[0:669],J); cv2.imwrite('assets/b3_resim.jpg',e[676:1342],J)
m=o[674:1342]; cv2.imwrite('assets/b3_yuz.jpg',m[6:660,232:600],J)      # yuz: 368x654 (9:16)
prep.prep('b3_ev',mix=.55); prep.prep('b3_yuz',mix=.55)
u=prep.upscale(cv2.imread('assets/b3_resim.jpg'),mix=.55); cv2.imwrite('assets/b3_resim_u.png',u); print(u.shape)
