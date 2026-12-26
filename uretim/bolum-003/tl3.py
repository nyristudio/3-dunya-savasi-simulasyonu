# 3. bolum "AYNI YUZ": zaman cizelgesi. Kesmeler 0.25 sn izgarasinda (120 vuru).
CUT=[('serit',0.),('lider',2.75),('kapi',5.25),('resim',8.75),('yarim',11.25),('tel',12.0),('uyari',13.0),('savas',15.25),('karar',18.25),('son',22.75)]
END=25.5; SIYAH=24.95; KARAR=18.25; BITIS=22.75     # BITIS: geri sayimin sifiri
K='/home/claude/ww3/'
KAY=dict(soru=K+'b3/assets/soru.mp3',anne=K+'b3/assets/anne.mp3',adam=K+'b3/assets/adam.mp3',tel=K+'b3/assets/tel.mp3',abd=K+'b2/assets/abd.mp3',rus=K+'b2/assets/rus.mp3',vo2=K+'audio/vo2.mp3',vo3=K+'audio/vo3.mp3')
# (kaynak, bas, son, yerlesim)
VO=[('soru',.03,2.74,.05),('abd',.10,1.26,2.92),('rus',.10,1.28,3.94),('anne',.03,.74,5.42),('anne',.98,2.26,6.42),('adam',.02,.50,8.00),('adam',1.06,1.93,8.84),
    ('adam',2.35,3.19,13.04),('adam',3.41,4.34,14.10),('vo3',1.06,3.62,15.42),('vo2',17.36,19.05,18.62),('vo3',15.86,17.12,20.95),('tel',.05,1.84,23.02)]
KES=10.10           # iki yarim fotografin birlestigi an
def at(i,x): k,a,b,t=VO[i]; return t+x-a
