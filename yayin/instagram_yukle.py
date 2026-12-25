"""Onaylı ve henüz yayınlanmamış bölümleri Instagram'a Reels olarak gönderir.

GitHub Actions içinde çalışır (bkz. .github/workflows/yayinla.yml).
Gizli anahtar: IG_ACCESS_TOKEN (depo Secrets; isteğe bağlı IG_USER_ID). Koda yazılmaz.

Bir bölüm şu durumda yayınlanır:
  videolar/<bölüm>/KULLANICI_ONAYI var  (kullanıcı "paylaş" dedi)
  videolar/<bölüm>/yayin.json yok       (daha önce yayınlanmamış)
Video ve kapak GitHub'ın herkese açık ham dosya adresiyle Instagram'a verilir.
Klasörde YAYIN_SAATI dosyası varsa (İstanbul saati, "2026-12-26 20:00") o andan önce yayınlanmaz; saat gelince kendiliğinden çıkar.
Klasörde ORTAK dosyası varsa oradaki hesap videoya ortak çağrılır; kabul edince aynı video iki profilde birden görünür.

Kilit: yalnızca yayin/hesap.json içindeki hesaba paylaşılır. O dosyada hesap adı boşken hiçbir şey yayınlanmaz.
Diğer serilerin hesapları (YASAK listesi) hiçbir koşulda kullanılmaz.

Bağlantı denemesi (hiçbir şey paylaşmaz):  python3 yayin/instagram_yukle.py dene
Repo herkese açık: anahtar, başka hesapların adı ve reklam hesabı numarası hiçbir çıktıya yazılmaz.
"""
import calendar, glob, json, os, re, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

SURUM = "v26.0"  # Meta sürümü; v21.0 21.01.2027'de kapanıyor
TESHIS = []
HESAP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hesap.json"), encoding="utf-8"))
HEDEF = HESAP["kullanici_adi"].lstrip("@").strip()
YASAK = {"cizgikesitai", "dumanlikent.ai", "milyonlukhayat.ai", "cizgiseltarihai"}
TOKEN = "".join(os.environ.get("IG_ACCESS_TOKEN", "").split()).strip("'\"")
IG_API, FB_API = f"https://graph.instagram.com/{SURUM}", f"https://graph.facebook.com/{SURUM}"
API = IG_API if TOKEN.startswith("IG") else FB_API
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "")


def gizle(t):
    """Meta bazı hata yazılarında anahtarın kendisini geri yollar; dosyaya ve kayda düşmesin."""
    t = str(t)
    if TOKEN:
        t = t.replace(TOKEN, "***").replace(urllib.parse.quote(TOKEN), "***")
    return re.sub(r"(EAA|IG)[A-Za-z0-9_\-]{20,}", "***", t)


def call(method, path, soft=False, **params):
    params["access_token"] = TOKEN
    q = urllib.parse.urlencode(params)
    req = (urllib.request.Request(f"{API}/{path}?{q}") if method == "GET"
           else urllib.request.Request(f"{API}/{path}", data=q.encode(), method="POST"))
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        msg = gizle(e.read().decode())[:500]
        if soft:
            return {"error": msg}
        sys.exit(f"Instagram hatası ({path}): {msg}")


def public_url(path, sha):
    return f"https://raw.githubusercontent.com/{REPO}/{sha}/{path}"


def ara(kaynak, adaylar):
    """Adaylar içinde hedef hesabı arar. Kayda yalnızca sayı düşer, başka hesapların adı düşmez."""
    bulunan = next((a["id"] for a in adaylar if a.get("username") == HEDEF), None)
    TESHIS.append(f"{kaynak}: {len(adaylar)} hesap, hedef {'var' if bulunan else 'yok'}")
    return bulunan


def find_account():
    """Anahtarın yetkili olduğu hesaplar içinden yayin/hesap.json'daki hesabın numarasını bulur."""
    if API == IG_API:  # "Instagram login" anahtarı tek hesaba aittir
        r = call("GET", "me", fields="user_id,username")
        return ara("instagram girişi", [{"id": str(r.get("user_id", "")), "username": r.get("username")}])
    # Birleşik giriş (Unified login) anahtarı: izin verilen hesap numaraları anahtarın kendi bilgisinde yazar
    r = call("GET", "debug_token", soft=True, input_token=TOKEN)
    izin = (r.get("data") or {}).get("granular_scopes") or []
    nolar = {str(n) for i in izin if i.get("scope", "").startswith("instagram") for n in i.get("target_ids") or []}
    bilgi = [call("GET", n, soft=True, fields="id,username") for n in sorted(nolar)]
    kimlik = ara("anahtar bilgisi", [b for b in bilgi if b.get("username")])
    if kimlik:
        return kimlik
    r = call("GET", "me/accounts", soft=True, fields="instagram_business_account{id,username}")
    kimlik = ara("facebook sayfaları", [p["instagram_business_account"] for p in r.get("data", []) if p.get("instagram_business_account")])
    if kimlik:
        return kimlik
    for acc in call("GET", "me/adaccounts", soft=True, fields="id").get("data", []):
        r = call("GET", f"{acc['id']}/connected_instagram_accounts", soft=True, fields="id,username")
        kimlik = ara("reklam hesabı", r.get("data", []))
        if kimlik:
            return kimlik
    return None


def baglan():
    """Anahtarı ve hesabı doğrular, hesap numarasını döndürür. Yanlış hesapsa durur."""
    if not TOKEN:
        sys.exit("IG_ACCESS_TOKEN bu depoda tanımlı değil (Settings > Secrets and variables > Actions).")
    kimlik = IG_USER_ID or str(HESAP.get("hesap_no") or "").strip()
    if kimlik and "error" in call("GET", kimlik, soft=True, fields="username"):
        TESHIS.append("anahtar yazılı hesap numarasını okuyamadı"); kimlik = ""   # anahtarın gördüğü hesaplarda ara
    kimlik = kimlik or find_account()
    if not kimlik:
        sys.exit(f"Anahtar çalışıyor olabilir ama @{HEDEF} hesabını görmüyor. Anahtarı alırken bu hesabı seçip izin ver ya da IG_USER_ID ekle.")
    ad = call("GET", kimlik, fields="username").get("username")
    if ad != HEDEF or ad in YASAK:
        sys.exit(f"Bu anahtar başka bir hesaba bağlı; bu projenin videoları yalnızca @{HEDEF} hesabına atılır.")
    print("Hesap doğru: @" + HEDEF)
    return kimlik


def yayin_ani(folder):
    """YAYIN_SAATI dosyası: "2026-12-26 20:00" (İstanbul, UTC+3). Dosya yoksa hemen yayınlanır."""
    yol = os.path.join(folder, "YAYIN_SAATI")
    if not os.path.exists(yol):
        return 0
    yazi = open(yol, encoding="utf-8").read().strip()[:16]
    try:
        return calendar.timegm(time.strptime(yazi, "%Y-%m-%d %H:%M")) - 3 * 3600
    except ValueError:
        sys.exit(f"{os.path.basename(folder)}/YAYIN_SAATI okunamadı; örnek: 2026-12-26 20:00")


def ortaklar(folder):
    """ORTAK dosyası: videoya ortak çağrılacak hesaplar (satır başına bir ad, en çok 3). Ortaklık sonradan eklenemez."""
    yol = os.path.join(folder, "ORTAK")
    adlar = open(yol, encoding="utf-8").read().split() if os.path.exists(yol) else []
    return [a for a in (re.sub(r"[^A-Za-z0-9._]", "", a) for a in adlar) if a and a != HEDEF][:3]


def ortak_durumu(media_id):
    r = call("GET", f"{media_id}/collaborators", soft=True).get("data") or []
    return {o.get("username", "?"): o.get("invite_status", "?") for o in r}


def publish(folder, sha, uid):
    caption = open(os.path.join(folder, "aciklama.txt"), encoding="utf-8").read().strip()
    try:  # 5 etiket sınırı, görünmez karakter, em dash (araclar/aciklama_kontrol.py)
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "araclar"))
        from aciklama_kontrol import temizle
        caption, notlar = temizle(caption)
        for n in notlar:
            print("  açıklama:", n)
    except Exception as e:  # noqa - denetim hatası yayını durdurmaz
        print("  açıklama denetimi atlandı:", e)
    ortak = ortaklar(folder)
    ek = {"collaborators": json.dumps(ortak)} if ortak else {}
    if ortak:
        print("  ortak çağrılıyor:", ", ".join("@" + o for o in ortak))
    box = call("POST", f"{uid}/media", media_type="REELS",
               video_url=public_url(f"{folder}/video.mp4", sha),
               cover_url=public_url(f"{folder}/kapak.jpg", sha),
               caption=caption, share_to_feed="true",
               is_ai_generated="true", **ek)  # "AI info" etiketi; yalnızca yükleme anında verilebiliyor
    cid = box["id"]
    print(folder, "→ kapsayıcı", cid)
    for _ in range(90):
        info = call("GET", cid, fields="status_code,status")
        st = info.get("status_code")
        print("  durum:", st, info.get("status", ""))
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram videoyu işleyemedi: {folder}")
        time.sleep(10)
    # Çift paylaşım olmasın: sonuç belli olmasa da kayıt düşülür, bölüm kendiliğinden tekrar atılmaz.
    kayit = {"media_id": None, "link": None, "zaman": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    try:
        kayit["media_id"] = call("POST", f"{uid}/media_publish", creation_id=cid)["id"]
    except (OSError, KeyError, ValueError):
        kayit["belirsiz"] = "Bağlantı koptu. Sayfaya bak: video çıktıysa kalsın, çıkmadıysa bu dosyayı silip yeniden başlat."
    if kayit["media_id"]:
        try:
            kayit["link"] = call("GET", kayit["media_id"], soft=True, fields="permalink").get("permalink")
            if ortak:
                kayit["ortak"] = ortak_durumu(kayit["media_id"]) or {o: "davet edildi" for o in ortak}
        except (OSError, ValueError):
            pass
    with open(os.path.join(folder, "yayin.json"), "w", encoding="utf-8") as f:
        json.dump(kayit, f, ensure_ascii=False, indent=1)
    if not kayit["media_id"]:
        sys.exit("Paylaşımın sonucu belli değil, sayfadan kontrol et.")
    print("  yayınlandı:", kayit["link"])


def main():
    if not HEDEF:
        print("yayin/hesap.json içinde hesap adı yok; yayın kapalı."); return "yayın kapalı (hesap adı yok)"
    if "dene" in sys.argv[1:]:
        kimlik = baglan()
        kota = call("GET", f"{kimlik}/content_publishing_limit", soft=True, fields="quota_usage,config")
        if "error" in kota:
            sys.exit("Hesap doğru ama paylaşma izni yok: " + kota["error"][:200])
        ozet = f"bağlantı tamam: @{HEDEF}, paylaşma izni var"
        yayinda = []
        for y in sorted(glob.glob("videolar/*/yayin.json")):
            mid = json.load(open(y, encoding="utf-8")).get("media_id")
            if mid:
                yayinda.append((os.path.basename(os.path.dirname(y)), mid))
        if yayinda:  # yorum okuma izni
            r = call("GET", f"{yayinda[-1][1]}/comments", soft=True, fields="id", limit=1)
            ozet += f", yorum okuma izni {'yok: ' + r['error'][:120] if 'error' in r else 'var'}"
            hesap = call("GET", kimlik, soft=True, fields="followers_count,media_count")
            ozet += f", {hesap.get('followers_count')} takipçi, {hesap.get('media_count')} gönderi"
        for ad, mid in yayinda:  # ölçüm: yalnızca sayılar, takipçi adı yazılmaz
            m = call("GET", mid, soft=True, fields="is_ai_generated")
            olcu = {"yapay_zeka_etiketi": m.get("is_ai_generated", "bilinmiyor")} if "error" not in m else {"hata": "video sayfada bulunamadı"}
            for alan in ("views", "reach", "likes", "comments", "shares", "saved", "follows", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate"):
                r = call("GET", f"{mid}/insights", soft=True, metric=alan).get("data") or []
                if r and r[0].get("values"):
                    olcu[alan] = r[0]["values"][0].get("value")
            ortak = ortak_durumu(mid)
            if ortak:
                olcu["ortak"] = ortak
            print("ölçüm:", ad, olcu); ozet += f"\n  {ad}: " + json.dumps(olcu, ensure_ascii=False)
        print(ozet, "| Hiçbir şey paylaşılmadı."); return ozet
    todo = sorted(d for d in glob.glob("videolar/*")
                  if os.path.exists(f"{d}/KULLANICI_ONAYI") and not os.path.exists(f"{d}/yayin.json"))
    if not todo:
        print("Yayınlanacak yeni bölüm yok."); return "onaylı yeni bölüm yok"
    bekle = {d: yayin_ani(d) - time.time() for d in todo}
    if min(bekle.values()) > 0:
        ilk = min(bekle, key=bekle.get); ne = f"{os.path.basename(ilk)}, {time.strftime('%d.%m.%Y %H:%M', time.gmtime(yayin_ani(ilk) + 3 * 3600))} (İstanbul)"
        if bekle[ilk] > 55 * 60:
            print("Sırada:", ne); return "sırada: " + ne
        print("Saatine az kaldı, bekleniyor:", ne, flush=True); time.sleep(bekle[ilk])
    todo = [d for d in todo if yayin_ani(d) <= time.time()]
    # Çift paylaşım koruması: son yayından 90 dk geçmediyse bekle (ZORLA=true hariç)
    son = 0
    for y in glob.glob("videolar/*/yayin.json"):
        try:
            z = json.load(open(y)).get("zaman", "")
            son = max(son, calendar.timegm(time.strptime(z, "%Y-%m-%d %H:%M UTC")))
        except Exception:
            pass
    if os.environ.get("ZORLA", "").lower() != "true" and time.time() - son < 90 * 60:
        print("Son yayından 90 dk geçmedi; bu tur atlandı."); return "atlandı: son yayından 90 dk geçmedi"
    kimlik = baglan()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    publish(todo[0], sha, kimlik)  # her çalışmada en fazla 1 Reels
    return "yayınlandı: " + os.path.basename(todo[0])


if __name__ == "__main__":
    # Sonucu depoya not düşer (Actions kayıtları her yerden okunamadığı için)
    durum = "HATA: beklenmeyen hata, Actions kaydına bak"; bos = False
    try:
        durum = "OK: " + main()
        bos = os.environ.get("TETIK") == "schedule" and not durum.startswith("OK: yayınlandı")   # saatli kontrol boş geçtiyse kayıt kirlenmesin
    except SystemExit as e:
        durum = f"HATA: {e} | " + " ; ".join(TESHIS)
        sys.exit(gizle(durum))
    finally:
        os.makedirs("videolar", exist_ok=True)
        if not bos:
            open("videolar/son_durum.txt", "w", encoding="utf-8").write(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()) + " | " + gizle(durum) + "\n")
