from fx import *; from tl import S,END; import over
import shots1 as s1, shots2 as s2, shots3 as s3, shots4 as s4, shots5 as s5
SH={'anne':(s1.s_anne,s1.s_anne_ui),'gemi':(s1.s_gemi,s1.s_gemi_ui),'sapka':(s1.s_isim,s1.s_isim_ui),'dunya':(s2.s_dunya,None),'harita':(s3.s_harita,s3.s_harita_ui),
 'baslik':(s4.s_baslik,s4.s_baslik_ui),'dede':(s4.s_dede,s4.s_dede_ui),'asker':(s4.s_asker,s4.s_asker_ui),'masa1':(s4.s_masa1,s4.s_masa1_ui),'koltuk':(s4.s_koltuk,None),'masa2':(s4.s_masa2,None),
 'kapat':(s5.s_kapat,s5.s_kapat_ui),'ac':(s5.s_ac,s5.s_ac_ui),'begeni':(s5.s_begeni,s5.s_begeni_ui),'takip':(s5.s_takip,s5.s_takip_ui),'yorum':(s5.s_yorum,s5.s_yorum_ui),'radar':(s5.s_radar,s5.s_radar_ui),'hayalet':(s5.s_hayalet,None),'telefon':(s5.s_telefon,None),'anne2':(s5.s_anne2,None),'son':(s5.s_son,s5.s_son_ui)}
ORD=[k for k,_ in sorted(S.items(),key=lambda q:q[1][0])]
def which(t):
    for k in ORD:
        a,b=S[k]
        if a-1e-6<=t<b-1e-6: return k,a
    return ORD[-1],S[ORD[-1]][0]
def frame(n):
    t=n/FPS; k,a=which(t); f,ui=SH[k]; fr=f(t,t-a,n)
    if ui: ui(fr,t,t-a,n)
    over.hud(fr,t,n); over.subs(fr,t)
    return fr
