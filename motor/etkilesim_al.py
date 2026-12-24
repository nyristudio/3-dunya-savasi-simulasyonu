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
    kl = os.path.dirname(y[-1]); mid = json.load(open(y[-1]))["media_id"]
    m = get(mid, fields="like_count,comments_count,owner")
    if "error" in m:
        sys.exit("Instagram: " + m["error"])
    yorum, r = [], get(f"{mid}/comments", fields="text,username,timestamp", limit=50)
    hata = r.get("error")
    while r.get("data"):
        yorum += r["data"]; n = r.get("paging", {}).get("next"); r = get(n) if n else {}
    i = {v["name"]: v["values"][0]["value"] for v in get(f"{mid}/insights", metric="saved,shares,reach").get("data", [])}
    uid = (m.get("owner") or {}).get("id") or os.environ.get("IG_USER_ID", "") or json.load(open("yayin/hesap.json", encoding="utf-8")).get("hesap_no", "")
    h = get(uid, fields="followers_count") if uid else {}
    e = {"zaman": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "media_id": mid, "begeni": m.get("like_count", 0),
         "yorum_sayisi": m.get("comments_count", 0), "kaydetme": i.get("saved", 0), "paylasma": i.get("shares", 0),
         "erisim": i.get("reach", 0), "takipci": h.get("followers_count", 0), "yorum_hatasi": hata, "yorumlar": yorum}
    json.dump(e, open(TAM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ozet = {k: v for k, v in e.items() if k != "yorumlar"}
    json.dump(ozet, open(f"{kl}/etkilesim_ozet.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if hata or (e["yorum_sayisi"] and not yorum):
        sys.exit(f"Yorumlar okunamadı, karar verilmeyecek: {hata or 'liste boş geldi'}")
    print(kl, ozet)


if __name__ == "__main__":
    main()
