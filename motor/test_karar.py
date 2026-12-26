"""python3 motor/test_karar.py  ->  oy sayımını, gösterge hesabını ve dallanmayı dener (uydurma 5 bölümlük hikâyeyle)."""
import copy, itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karar import HIKAYE, GOSTERGE, brif, ekle, isle, oku, oy, say, son, yeni_durum
h = oku(HIKAYE); s = h["bolumler"]["1"]["secenek"]
for m, b in {"A": "A", "b": "B", "A!!!": "A", "kapat": "A", "KAPAT": "A", "Boğazı kapat reis": "A", "aç": "B", "AÇ gitsin": "B", "b bence": "B", "A - kapatalım": "A",
             "a bu ne güzel video olmuş": None, "kapat mı aç mı": None, "harika": None, "🇹🇷": None, "": None, "Ankara": None, "bravo": None}.items():
    assert oy(m, s) == b, (m, oy(m, s), b)
assert say([{"username": "ali", "text": "A", "timestamp": "1"}, {"username": "ali", "text": "B", "timestamp": "2"}, {"username": "can", "text": "kapat", "timestamp": "3"}], s) == {"A": 1, "B": 1}
try: isle(h, yeni_durum(h), {"ek": {"A": 2, "B": 2}}); raise AssertionError("eşit oy yakalanmadı")
except SystemExit as e: assert "eşit" in str(e)
d, k, o = isle(h, yeni_durum(h), {"begeni": 8}); assert (k, d["bolum"], d["bayraklar"]) == (None, "2", []) and "KARAR ÇIKMADI" in brif(h, d)   # hiç oy yok, yollar birleşiyor: hikâye kararsız sürer
s2 = h["bolumler"]["2"]["secenek"]
for m, b in {"aç": "A", "açma": "B", "Kapıyı AÇMA!!": "B", "kapıyı aç": "A", "açsın bence": "A", "açmasın": "B", "B": "B", "sakın açma abla": "B", "acaba kim": None}.items(): assert oy(m, s2) == b, (m, oy(m, s2), b)
try: isle(h, d, {"yorumlar": []}); raise AssertionError("ayrılan yolda oysuz geçildi")
except SystemExit as e: assert "eşit" in str(e)
d, k, o = isle(h, yeni_durum(h), {"begeni": 900, "takipci": 1500, "yorumlar": [{"username": f"u{i}", "text": "kapat" if i < 7 else "aç", "timestamp": str(i)} for i in range(10)]})
assert (k, o, d["bolum"], d["asker"], d["bayraklar"]) == ("A", {"A": 7, "B": 3}, "2", 1500, ["bogaz_kapali"])
d, k, o = isle(h, d, {"karar": "B"}); assert d["bolum"] == "3B" and "yazılmadı" in brif(h, d)
try: isle(h, d, {"karar": "A"}); raise AssertionError("yazılmamış bölüm yakalanmadı")
except SystemExit as e: assert "yazılmadı" in str(e)
u3 = {"A": {"yazi": "SOL", "anahtar": ["sol", "sola"]}, "B": {"yazi": "SAĞ", "anahtar": ["sağ", "sağa"]}, "C": {"yazi": "HİÇBİRİ", "anahtar": ["hiçbirine", "hiçbiri", "kimseye"]}}   # üçüncü yol
for m, b in {"Hiçbirine!!!": "C", "KİMSEYE vermeyiz": "C", "hiçbiri": "C", "sola": "A", "B": "B", "ne sola ne sağa": None}.items(): assert oy(m, u3) == b, (m, oy(m, u3), b)
h3 = copy.deepcopy(h); h3["bolumler"]["1"]["secenek"] = {k: {**v, "etki": {}, "bayrak": "y" + k, "sonraki": "3" + k} for k, v in u3.items()}
yz = lambda *t: {"yorumlar": [{"username": f"k{i}", "text": m, "timestamp": str(i)} for i, m in enumerate(t)]}
d3, k3, o3 = isle(h3, yeni_durum(h3), yz("hiçbirine", "sola", "kimseye", "A", "hiçbiri")); assert (k3, o3, d3["bolum"]) == ("C", {"A": 2, "B": 0, "C": 3}, "3C")
try: isle(h3, yeni_durum(h3), yz("sola", "hiçbirine")); raise AssertionError("iki yol berabereyken karar verildi")
except SystemExit as x: assert "eşit" in str(x)
e = ekle({"begeni": 10, "yorumlar": [{"username": "a", "text": "A"}]}, "A=2,b=9, begeni=340"); _, k, o = isle(h, yeni_durum(h), e)
assert (k, o, e["begeni"]) == ("B", {"A": 3, "B": 9}, 350)   # YouTube ve TikTok oyları toplama katılır
try: ekle({}, "D=5"); raise AssertionError("yanlış ek yakalanmadı")
except SystemExit: pass
def bol(n, x, y): return {"ad": n, "kanca": "k", "olay": "o", "merak": "m", "secenek": {"A": {"yazi": "A", "anahtar": ["sol"], "etki": {"ordu": 9, "ekonomi": -12}, "bayrak": n + "a", "sonraki": x}, "B": {"yazi": "B", "anahtar": ["sag"], "etki": {"diplomasi": 14, "moral": -6}, "bayrak": n + "b", "sonraki": y}}}
u = dict(h, bolumler={"1": bol("1", "2A", "2B"), "2A": bol("2A", "3", "3"), "2B": bol("2B", "3", "3"), "3": bol("3", "4", "4"), "4": {"ad": "son", "kanca": "k", "olay": "o", "final": True, "sonlar": [
    {"ad": "çöküş", "kosul": {"ekonomi_en_fazla": 15}, "ozet": "."}, {"ad": "köprü", "kosul": {"bayrak": "3b", "diplomasi_en_az": 60}, "ozet": "."}, {"ad": "yalnız", "kosul": {}, "ozet": "."}]}})
sonlar = set()
for yol in itertools.product("AB", repeat=3):
    d = yeni_durum(u)
    for x in yol: d, _, _ = isle(u, d, {"karar": x, "begeni": 300}); assert brif(u, d) and all(0 <= d["gosterge"][g] <= 100 for g in GOSTERGE)
    assert d["bolum"] == "4"; sonlar.add(son(u, d)["ad"])
assert len(sonlar) >= 2, sonlar
print("Tamam: oy sayımı, eşitlik, dallanma ve sonlar doğru çalışıyor.")
