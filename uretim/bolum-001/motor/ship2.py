import cv2,numpy as np
u=cv2.imread('test/ship0.jpg'); h,w=u.shape[:2]; f=u.astype(np.int32); B,G,R=f[:,:,0],f[:,:,1],f[:,:,2]
T=((R>B*.98+6)&(R>58)).astype(np.uint8)*255; T=cv2.medianBlur(T,3)
m=np.zeros((h,w),np.uint8); P=lambda q: cv2.fillPoly(m,[np.int32(q)],255,cv2.LINE_AA)
L=T.copy(); L[:, 822:]=0; L[:96]=0; L[470:]=0; L[:330,:600]=0; L[96:345,:705]=0; g_=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY).astype(np.float32); hp=(g_-cv2.GaussianBlur(g_,(0,0),16)>16).astype(np.uint8)*255; hp[:,792:]=0; L[96:345,705:822]=np.minimum(L,hp)[96:345,705:822]; m=np.maximum(m,L)
Rr=T.copy(); Rr[:,:1165]=0; Rr[:398]=0; Rr[500:]=0; m=np.maximum(m,Rr)
P([(168,430),(240,437),(420,460),(600,463),(870,473),(1240,485),(1400,490),(1636,496),(1622,541),(200,545)])
P([(640,352),(780,350),(782,378),(850,384),(872,470),(640,470)]); P([(937,440),(955,350),(1008,345),(1022,358),(1018,440)]); P([(1082,440),(1100,365),(1150,372),(1146,440)])
for q in ([(866,434),(952,434),(938,456),(884,456)],[(968,432),(1060,432),(1046,458),(984,458)],[(1078,438),(1182,438),(1166,462),(1094,462)],[(870,462),(1240,470),(1240,492),(870,480)],[(778,372),(793,122),(799,100),(806,122),(812,240),(826,372)]): P(q)
for x in range(880,1240,30): cv2.line(m,(x,436),(x,482),255,3,cv2.LINE_AA)
for a,b in (((800,104),(176,362)),((800,130),(620,350)),((800,140),(985,348)),((985,348),(1125,368)),((1130,300),(1122,366)),((1108,322),(1104,366)),((1125,368),(1626,440)),((176,362),(172,430)),((1626,440),(1626,496)),): cv2.line(m,a,b,255 if a[0]!=800 else 120,2,cv2.LINE_AA)
for a,b,k in (((712,245),(884,249),5),((718,220),(872,222),6),((752,188),(846,190),5),((772,161),(826,161),6),((740,280),(790,285),5),((806,280),(858,284),5),((856,249),(858,284),4)): cv2.line(m,a,b,255,k,cv2.LINE_AA)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); n,lb,st,_=cv2.connectedComponentsWithStats((m>90).astype(np.uint8)); keep=np.isin(lb,[i for i in range(1,n) if st[i,4]>260]); m=np.where(keep,m,0).astype(np.uint8); m=cv2.GaussianBlur(m,(0,0),.9)
l=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; l=np.minimum(l,.62); l=l-cv2.GaussianBlur(l,(0,0),45)*.75; l=np.clip((l+.10)*.9,0,.6)*(m/255.); np.savez_compressed('assets/ship.npz',m=m,l=(l*255).astype(np.uint8)); cv2.imwrite('test/ship1.jpg',np.vstack([255-m,(l*400).clip(0,255).astype(np.uint8)])[::2,::2])
