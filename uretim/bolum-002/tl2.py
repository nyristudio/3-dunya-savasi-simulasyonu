# 2. bolum "24. KISI": zaman cizelgesi. Kesmeler 0.25 sn izgarasinda (120 vuru).
CUT=[('hayalet',0.),('liman',1.75),('batis',4.0),('lider',6.5),('adam',11.25),('bos',13.5),('kapi',16.5),('tel',19.75),('anne',20.75),('mercek',23.75),('karar',26.75),('kol',30.25)]
END=31.75; SIYAH=31.25
# (kaynak, bas, son, yerlesim)
VO=[('anlatici',.08,1.66,.08),('anlatici',2.01,3.34,1.90),('anlatici',3.66,5.90,4.10),('anlatici',6.38,7.66,6.60),('anlatici',7.86,8.80,8.00),('abd',.10,1.26,9.05),('rus',.10,1.28,9.98),
    ('anlatici',9.11,11.12,11.36),('anlatici',11.41,12.86,13.60),('anlatici',13.12,14.30,15.22),('kapidaki',3.80,5.54,17.95),('ogul_tel',.06,2.90,20.86),('anne',.12,2.60,24.15),('anlatici',14.61,15.50,27.00),('anlatici',15.81,16.62,28.15)]
VUR=(16.62,16.98,17.34)   # kapi vurusu
def at(i,x): k,a,b,t=VO[i]; return t+x-a
