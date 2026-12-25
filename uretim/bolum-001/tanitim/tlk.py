# 21 sn'lik kisa deneme: zaman cizelgesi (goruntu ve ses ayni yerden okur). Kesmeler 0.25 sn izgarasinda.
CUT=[('bol',0.),('harita',1.75),('a1',4.25),('a2',5.5),('b1',7.75),('b2',9.75),('masa',12.5),('radar',13.75),('hayalet',15.75),('telefon',16.75),('anne',18.0),('son',20.0),('koltuk',21.0)]
END=23.25; K=1.06   # K: anlatici hizi
# (kaynak, bas, son, yerlesim)  bas/son ORIJINAL kayda gore
VO=[('vo2',17.57,19.06,.10),('vo2',6.345,8.62,1.90),('vo3',0.0,1.33,4.27),('vo3',1.53,3.62,5.58),('vo3',4.12,5.08,7.80),('vo3',5.22,6.26,8.78),
    ('vo3',6.60,9.34,9.82),('vo3',16.18,17.28,12.60),('vo3',17.33,20.47,13.80),('ogul',3.80,5.54,18.10),('vo2',24.79,26.94,20.95)]
def at(i,x): k,a,b,t=VO[i]; return t+(x-a)/(1. if k=='ogul' else K)   # kaynaktaki an -> videodaki an
