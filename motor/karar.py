#!/usr/bin/env python3
"""Karar motoru: beğeni, takip ve yorumları oyuna çevirir, sıradaki bölümü seçer.

Kural (videoda söylenen):   beğeni -> ORDU,  takip -> ASKER,  yorum -> EMİR (A / B oyu)
Ek (istenirse açıklamada):  kaydetme -> EKONOMİ,  paylaşma -> DİPLOMASİ

Kullanım
  python3 motor/karar.py goster                       # ülkenin durumu ve sıradaki karar
  python3 motor/karar.py isle etkilesim.json          # bölümü kapat, sonraki bölümün brifini yaz
  python3 motor/karar.py isle etkilesim.json --ek A=12,B=7,begeni=340,takipci=25   # YouTube ve TikTok sayıları
  python3 motor/karar.py dene A                       # hiçbir şeyi kaydetmeden "A çıkarsa ne olur"
etkilesim.json: {"begeni":0,"takipci":0,"kaydetme":0,"paylasma":0,"yorumlar":[{"username":"","text":"","timestamp":""}]}
"""
import copy, json, math, os, re, sys, time

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIKAYE, DURUM = os.environ.get("HIKAYE") or os.path.join(KOK, "hikaye/sezon1.json"), os.path.join(KOK, "hikaye/durum.json")
GOSTERGE = ("ordu", "ekonomi", "diplomasi", "moral")
YAZI = {"ordu": "ORDU", "ekonomi": "EKONOMİ", "diplomasi": "DİPLOMASİ", "moral": "MORAL"}


def oku(p, yoksa=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else copy.deepcopy(yoksa)


def yaz(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def yeni_durum(h):
    return {"bolum": "1", "sira": 1, "gosterge": {k: h["baslangic"][k] for k in GOSTERGE},
            "asker": h["baslangic"]["asker"], "bayraklar": [], "gecmis": []}


def kucuk(t):
    return t.replace("I", "ı").replace("İ", "i").lower()


def oy(metin, secenek):
    """Yorumu oya çevirir. Tek başına/başta duran A-B ya da seçeneğin anahtar sözü sayılır.
    İki tarafı birden söyleyen ya da hiçbirini söylemeyen yorum oy değildir.
    Ekranda iki seçenek olsa da takipçiler kendi yolunu yazarsa (üçüncü yol, C) o da sayılır."""
    k = re.findall(r"[a-zçğıöşü]+", kucuk(metin))
    if not k:
        return None
    bulunan = set()
    for harf, s in secenek.items():
        h = harf.lower()
        if k[0] == h and (len(k) == 1 or len(k) <= 3 or re.match(rf"\s*{h}\s*[-–:.,!)]", kucuk(metin))):
            bulunan.add(harf)
        if any(kucuk(a) in k for a in s["anahtar"]):
            bulunan.add(harf)
    return bulunan.pop() if len(bulunan) == 1 else None


def say(yorumlar, secenek):
    """Bir kişi = bir oy; kişinin en son geçerli yorumu sayılır."""
    son = {}
    for i, y in enumerate(sorted(yorumlar, key=lambda y: y.get("timestamp", ""))):
        o = oy(y.get("text", ""), secenek)
        if o:
            son[y.get("username") or f"anonim-{i}"] = o
    return {h: sum(v == h for v in son.values()) for h in secenek}


def puan(adet, kat, tavan):
    """Az etkileşim de hissedilsin, çok etkileşim oyunu bozmasın diye logaritmik."""
    return min(tavan, round(kat * math.log10(1 + max(0, adet))))


def sinir(x):
    return max(0, min(100, x))


def ekle(e, metin):
    """YouTube ve TikTok sayılarını katar. Örnek: "A=12,B=7,begeni=340,takipci=25" """
    e = dict(e, ek=dict(e.get("ek") or {}))
    for p in filter(None, re.split(r"[,;\s]+", metin)):
        k, _, v = p.partition("=")
        if not v.isdigit() or not (k.upper() in tuple("ABC") or k in ("begeni", "takipci", "kaydetme", "paylasma")):
            raise SystemExit(f"Anlaşılmayan ek: {p}. Örnek: A=12,B=7,begeni=340,takipci=25")
        if k.upper() in tuple("ABC"): e["ek"][k.upper()] = e["ek"].get(k.upper(), 0) + int(v)
        else: e[k] = e.get(k, 0) + int(v)
    return e


def isle(h, d, e):
    b = h["bolumler"].get(d["bolum"])
    if not b:
        raise SystemExit(f"{d['bolum']} numaralı bölüm henüz yazılmadı; önce hikaye/sezon1.json içine eklenmeli.")
    if b.get("final"):
        raise SystemExit("Sezon bitti: " + son(h, d)["ad"])
    oylar = say(e.get("yorumlar", []), b["secenek"])
    oylar = {h: n + (e.get("ek") or {}).get(h, 0) for h, n in oylar.items()}
    yollar = {s["sonraki"] for s in b["secenek"].values()}
    kararsiz = not any(oylar.values()) and not e.get("karar") and len(yollar) == 1   # kimse oy vermedi, iki yol da aynı bölüme çıkıyor
    if list(oylar.values()).count(max(oylar.values())) > 1 and not e.get("karar") and not kararsiz:   # en çok oyu iki yol paylaşıyor
        raise SystemExit(f"Oylar eşit {oylar}. Karar verilmedi; süre uzatılsın ya da seçimi sen yap (--karar A).")
    kazanan = None if kararsiz else e.get("karar") or max(oylar, key=oylar.get)
    s = {"yazi": "KARAR ÇIKMADI", "etki": {}, "bayrak": None, "sonraki": yollar.pop()} if kararsiz else b["secenek"][kazanan]
    y = copy.deepcopy(d)
    ekle = dict(s["etki"])
    katki = {"ordu": puan(e.get("begeni", 0), 4, 16), "ekonomi": puan(e.get("kaydetme", 0), 2, 6),
             "diplomasi": puan(e.get("paylasma", 0), 2, 6)}
    for k in GOSTERGE:
        y["gosterge"][k] = sinir(d["gosterge"][k] + ekle.get(k, 0) + katki.get(k, 0)
                                 + h["savas_yipranmasi"][k])
    y["asker"] = max(d["asker"], e.get("takipci", 0))
    if s["bayrak"]: y["bayraklar"].append(s["bayrak"])
    y["gecmis"].append({"bolum": d["bolum"], "ad": b["ad"], "karar": kazanan, "yazi": s["yazi"], "oylar": oylar,
                        "etki": ekle, "etkilesim_katkisi": katki, "zaman": time.strftime("%Y-%m-%d %H:%M")})
    y["bolum"], y["sira"] = s["sonraki"], d["sira"] + 1
    return y, kazanan, oylar


def son(h, d):
    g = d["gosterge"]
    for s in h["bolumler"][d["bolum"]]["sonlar"]:
        if all(v in d["bayraklar"] if k == "bayrak" else g[k.split("_en_")[0]] >= v if k.endswith("az")
               else g[k.split("_en_")[0]] <= v for k, v in s["kosul"].items()):
            return s


def brif(h, d):
    b, g, c = h["bolumler"].get(d["bolum"]), d["gosterge"], []
    c.append(f"# {d['sira']}. Bölüm: {b['ad'] if b else '(' + d['bolum'] + ' yolu, henüz yazılmadı)'}\n")
    if d["gecmis"]:
        o = d["gecmis"][-1]
        c.append(f"Önceki karar: **{o['karar'] + ' · ' if o['karar'] else ''}{o['yazi']}** ({', '.join(f'{k} {v}' for k, v in o['oylar'].items())} oy)\n")
    c.append("| ORDU | EKONOMİ | DİPLOMASİ | MORAL | ASKER |\n|---|---|---|---|---|\n"
             f"| {g['ordu']} | {g['ekonomi']} | {g['diplomasi']} | {g['moral']} | {d['asker']} |\n")
    if not b:
        c.append("Karar kesinleşti. Bu yolun bölümü README'deki kurallara göre yazılacak.\n")
        return "\n".join(c) + "\n"
    c.append(f"**Kanca (ilk 2 saniye):** {b['kanca']}\n\n**Olay:** {b['olay']}\n")
    iz = [v for k, v in b.get("bayraga_gore", {}).items() if k in d["bayraklar"]]
    if iz:
        c.append("**Senin kararının izi:** " + " ".join(iz) + "\n")
    if b.get("final"):
        s = son(h, d)
        c.append(f"**Hak edilen son:** {s['ad']}. {s['ozet']}\n")
    else:
        c.append(f"**Merak finali:** {b['merak']}\n\n**Karar ekranı:**\n")
        for harf, s in b["secenek"].items():
            e = ", ".join(f"{YAZI[k]} {v:+d}" for k, v in s["etki"].items())
            c.append(f"- **{harf} · {s['yazi']}** → {e} → {s['sonraki']} yolu")
    return "\n".join(c) + "\n"


def main():
    h = oku(HIKAYE); d = oku(DURUM) or yeni_durum(h)
    a = sys.argv[1:] or ["goster"]
    if a[0] == "goster":
        print(brif(h, d))
    elif a[0] == "dene":
        y, k, _ = isle(h, d, {"karar": a[1].upper(), "yorumlar": []}); print(brif(h, y))
    elif a[0] == "isle":
        e = oku(a[1]) or {}
        if "--karar" in a: e["karar"] = a[a.index("--karar") + 1].upper()
        if "--ek" in a: e = ekle(e, a[a.index("--ek") + 1])
        y, k, o = isle(h, d, e); yaz(DURUM, y)
        p = os.path.join(KOK, f"hikaye/brifler/{y['sira']:03d}-{y['bolum']}.md"); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(brif(h, y)); print(f"Karar {k} {o}. Brif: {os.path.relpath(p, KOK)}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
