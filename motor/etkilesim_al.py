"""Yayınlanmış son bölümün beğeni, yorum, kaydetme, paylaşma ve takipçi sayısını Instagram'dan alır.
Anahtar: IG_ACCESS_TOKEN (depo Secrets; koda yazılmaz). GitHub Actions: .github/workflows/karar.yml

Repo herkese açık olduğu için takipçi adları ve yorumları buraya yazılmaz:
  ETKILESIM (varsayılan: geçici klasör)/etkilesim.json  tam liste, motor/karar.py isle bunu okur, iş bitince silinir
  videolar/<bölüm>/etkilesim_ozet.json                  yalnızca sayılar, repoda kalır"""
import glob, json, os, re, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

TOKEN = "".join(os.environ.get("IG_ACCESS_TOKEN", "").split()).strip("'\"")
SURUM = "v26.0"  # Meta sürümü; v21.0 21.01.2027'de kapanıyor
API = f"https://graph.{'instagram' if TOKEN.startswith('IG') else 'facebook'}.com/{SURUM}"
TAM = os.environ.get("ETKILESIM") or os.path.join(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir(), "etkilesim.json")


def get(path, **p):
    p["access_token"] = TOKEN
    u = path if path.startswith("http") else f"{API}/{path}?{urllib.parse.urlencode(p)}"
    try:
        with urllib.request.urlopen(u, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": re.sub(r"(EAA|IG)[A-Za-z0-9_\-]{20,}", "***", e.read().decode())[:300]}


def main():
    if not TOKEN:
        sys.exit("IG_ACCESS_TOKEN tanımlı değil (repo > Settings > Secrets).")
    y = sorted(glob.glob("videolar/*/yayin.json"))
    if not y:
        sys.exit("Henüz yayınlanmış bölüm yok.")
    no = os.path.basename(os.path.dirname(y[-1])).split("-")[0]   # aynı bölümün tanıtımı (001-tanitim) da aynı soruyu sorar; oylar birleşir
    y = [p for p in y if os.path.basename(os.path.dirname(p)).split("-")[0] == no]
    kl, e, uid = os.path.dirname(y[0]), None, ""
    for p in y:
        mid = json.load(open(p, encoding="utf-8")).get("media_id")
        m = get(mid, fields="like_count,comments_count,owner") if mid else {"error": "video numarası yok"}
        if "error" in m:
            print("atlandı:", os.path.dirname(p), m["error"][:120]); continue
        yorum, r = [], get(f"{mid}/comments", fields="text,username,timestamp", limit=50)
        hata = r.get("error")
        while r.get("data"):
            yorum += r["data"]; n = r.get("paging", {}).get("next"); r = get(n) if n else {}
        i = {v["name"]: v["values"][0]["value"] for v in get(f"{mid}/insights", metric="saved,shares,reach").get("data", [])}
        if m.get("comments_count") and not yorum:
            hata = hata or "liste boş geldi"
        uid = uid or (m.get("owner") or {}).get("id")
        b = {"begeni": m.get("like_count", 0), "yorum_sayisi": m.get("comments_count", 0), "kaydetme": i.get("saved", 0), "paylasma": i.get("shares", 0), "erisim": i.get("reach", 0)}
        if e is None:
            e = {"zaman": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "videolar": [], **{k: 0 for k in b}, "takipci": 0, "yorum_hatasi": None, "yorumlar": []}
        for k, v in b.items():
            e[k] += v
        e["videolar"].append(os.path.basename(os.path.dirname(p))); e["yorumlar"] += yorum; e["yorum_hatasi"] = e["yorum_hatasi"] or hata
    if e is None:
        sys.exit("Instagram: bölümün hiçbir videosu okunamadı.")
    uid = uid or os.environ.get("IG_USER_ID", "") or json.load(open("yayin/hesap.json", encoding="utf-8")).get("hesap_no", "")
    e["takipci"] = (get(uid, fields="followers_count") if uid else {}).get("followers_count", 0)
    e["yorumlar"].sort(key=lambda v: str(v.get("timestamp", "")))   # bir kişinin son sözü geçerli
    json.dump(e, open(TAM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ozet = {k: v for k, v in e.items() if k != "yorumlar"}
    json.dump(ozet, open(f"{kl}/etkilesim_ozet.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if e["yorum_hatasi"]:
        sys.exit(f"Yorumlar okunamadı, karar verilmeyecek: {e['yorum_hatasi']}")
    print(kl, ozet)


if __name__ == "__main__":
    main()
