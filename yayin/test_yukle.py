"""python3 yayin/test_yukle.py  ->  yayın ve oy toplama kodunu sahte bir Meta ile dener. Gerçek hesaba dokunmaz."""
import io, json, os, runpy, shutil, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANAHTAR = "EAA" + "x7Q" * 30
HESAPLAR = {"111": "cizgikesitai", "222": "deneme.sayfasi"}


def kur(hesap="deneme.sayfasi", onay=True, no=""):
    k = tempfile.mkdtemp(); b = f"{k}/videolar/001-deneme"; os.makedirs(b)
    for d in ("yayin", "araclar", "motor"):
        shutil.copytree(f"{KOK}/{d}", f"{k}/{d}")
    json.dump({"kullanici_adi": hesap, "hesap_no": no}, open(f"{k}/yayin/hesap.json", "w"))
    open(f"{b}/aciklama.txt", "w").write("Deneme"); open(f"{b}/video.mp4", "w").write("v")
    if onay: open(f"{b}/KULLANICI_ONAYI", "w").write("deneme")
    return k


def calistir(k, dosya, *arg, izinli=("111", "222"), bozuk=None, anahtar=ANAHTAR, yorumlar=(), simdi=None, tetik="push"):
    """Betiği sahte Meta ile çalıştırır; (çıktı, istekler) döndürür."""
    istek, cikti = [], io.StringIO()

    def urlopen(r, timeout=0):
        url = r if isinstance(r, str) else r.full_url
        u = urllib.parse.urlparse(url); yol = u.path.split("/", 2)[2]
        p = dict(urllib.parse.parse_qsl(u.query or (r.data.decode() if not isinstance(r, str) and r.data else "")))
        istek.append((yol, p)); assert "/v26.0/" in u.path, u.path
        if bozuk and yol.endswith(bozuk[0]):
            if isinstance(bozuk[1], Exception): raise bozuk[1]
            raise urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(json.dumps({"error": {"message": bozuk[1]}}).encode()))
        y = {"debug_token": {"data": {"granular_scopes": [{"scope": "instagram_basic", "target_ids": list(izinli)}]}},
             "222/media": {"id": "K1"}, "K1": {"status_code": "FINISHED"}, "222/media_publish": {"id": "M1"},
             "222/content_publishing_limit": {"data": [{"quota_usage": 0}]}, "M1/comments": {"data": list(yorumlar)}, "M1/insights": {"data": []},
             "M1": {"permalink": "https://ornek/reel", "like_count": 40, "comments_count": len(yorumlar), "owner": {"id": "222"}}}.get(yol)
        if y is None:
            y = {"id": yol, "username": HESAPLAR[yol], "followers_count": 300} if yol in HESAPLAR else {"data": []}
        return io.BytesIO(json.dumps(y).encode())
    eski = (urllib.request.urlopen, sys.argv, sys.stdout, os.getcwd(), dict(os.environ))
    urllib.request.urlopen, sys.argv, sys.stdout = urlopen, [dosya, *arg], cikti
    saat, an = (time.time, time.sleep), [simdi]
    if simdi is not None:  # sahte saat: beklemeler anında geçer
        time.time, time.sleep = lambda: an[0], lambda s: an.__setitem__(0, an[0] + s)
    os.chdir(k); os.environ.update(TETIK=tetik, IG_ACCESS_TOKEN=anahtar, IG_USER_ID="", GITHUB_REPOSITORY="a/b", ETKILESIM=f"{k}/gecici.json")
    os.system("git init -q . 2>/dev/null; git -c user.name=t -c user.email=t@t commit -q --allow-empty -m t")
    try:
        runpy.run_path(dosya, run_name="__main__")
    except SystemExit as e:
        cikti.write(str(e.code or ""))
    finally:
        time.time, time.sleep = saat
        urllib.request.urlopen, sys.argv, sys.stdout = eski[:3]; os.chdir(eski[3]); os.environ.clear(); os.environ.update(eski[4])
    return cikti.getvalue(), istek


Y = "yayin/instagram_yukle.py"; oku = lambda k, p: open(f"{k}/{p}", encoding="utf-8").read()
paylasti = lambda i: sum(y.endswith("media_publish") for y, _ in i)

c, i = calistir(kur(hesap=""), Y); assert not i and "kapalı" in c                       # hesap adı yokken Meta'ya hiç gidilmez
c, i = calistir(kur(onay=False), Y); assert not i and "yeni bölüm yok" in c             # onaysız bölüm gitmez
k = kur(); c, i = calistir(k, Y, "dene"); assert not paylasti(i) and "bağlantı tamam" in oku(k, "videolar/son_durum.txt")  # deneme paylaşmaz
k = kur(); c, i = calistir(k, Y, izinli=["111"]); d = oku(k, "videolar/son_durum.txt")  # anahtar yalnızca öbür seriyi görüyorsa durur
assert not paylasti(i) and "görmüyor" in c and "cizgikesitai" not in c + d
k = kur(no="222"); c, i = calistir(k, Y); assert paylasti(i) == 1 and not any(y == "debug_token" for y, _ in i)   # yazılı hesap numarası kullanılır
c, i = calistir(kur(no="111"), Y); assert not paylasti(i) and "başka bir hesaba" in c                                # numara yanlış hesaba aitse durur
c, i = calistir(kur(no="222"), Y, bozuk=("222", "izin yok")); assert not paylasti(i)                                 # anahtar hesabı göremiyorsa paylaşmaz
c, i = calistir(kur(hesap="cizgikesitai"), Y); assert not paylasti(i) and "başka bir hesaba" in c  # YASAK listesi
k = kur(); c, i = calistir(k, Y); assert paylasti(i) == 1 and json.loads(oku(k, "videolar/001-deneme/yayin.json"))["media_id"] == "M1"
kap = next(p for y, p in i if y == "222/media"); assert kap["is_ai_generated"] == "true" and kap["media_type"] == "REELS"  # yapay zekâ etiketi açık
assert "collaborators" not in kap                                                        # ORTAK dosyası yoksa ortak çağrılmaz
c, i = calistir(k, Y); assert not paylasti(i)                                            # aynı bölüm ikinci kez atılmaz
k = kur(); open(f"{k}/videolar/001-deneme/ORTAK", "w").write("@ortak.sayfa\ndeneme.sayfasi\n"); c, i = calistir(k, Y)
kap = next(p for y, p in i if y == "222/media"); assert json.loads(kap["collaborators"]) == ["ortak.sayfa"] and paylasti(i) == 1
assert json.loads(oku(k, "videolar/001-deneme/yayin.json"))["ortak"] == {"ortak.sayfa": "davet edildi"}  # ortak kayda geçer
k = kur(); open(f"{k}/videolar/001-deneme/ORTAK", "w").write("ortak.sayfa"); c, i = calistir(k, Y, bozuk=("222/media", "ortak eklenemiyor"))
assert not paylasti(i) and not os.path.exists(f"{k}/videolar/001-deneme/yayin.json")      # ortak eklenemezse yarım paylaşım yapmaz
k = kur(); json.dump({"media_id": "M1"}, open(f"{k}/videolar/001-deneme/yayin.json", "w")); c, i = calistir(k, Y, "dene")
assert not paylasti(i) and "001-deneme: {" in oku(k, "videolar/son_durum.txt")            # ölçüm yayındaki her videoyu yazar
k = kur(); c, i = calistir(k, Y, bozuk=("media_publish", TimeoutError())); assert "belli değil" in c
c, i = calistir(k, Y); assert not paylasti(i)                                            # sonuç belirsizse de tekrar atılmaz
k = kur(); c, i = calistir(k, Y, bozuk=("222/media", f"Malformed access token {ANAHTAR}")); d = oku(k, "videolar/son_durum.txt")
assert ANAHTAR not in c + d and ANAHTAR[:30] not in c + d and "***" in d                 # anahtar hiçbir çıktıya düşmez
k = kur(); json.dump({"media_id": "M1"}, open(f"{k}/videolar/001-deneme/yayin.json", "w"))
c, i = calistir(k, "motor/etkilesim_al.py", yorumlar=[{"username": "gizli_takipci", "text": "A", "timestamp": "1"}])
ozet = oku(k, "videolar/001-deneme/etkilesim_ozet.json"); assert "gizli_takipci" not in ozet + c and json.loads(ozet)["begeni"] == 40
assert "gizli_takipci" in oku(k, "gecici.json")                                          # oy sayımı için tam liste yalnızca geçici dosyada
os.makedirs(f"{k}/videolar/001-tanitim"); json.dump({"media_id": "M1"}, open(f"{k}/videolar/001-tanitim/yayin.json", "w"))
c, i = calistir(k, "motor/etkilesim_al.py", yorumlar=[{"username": "u", "text": "A", "timestamp": "1"}])
z = json.loads(oku(k, "videolar/001-deneme/etkilesim_ozet.json")); assert z["begeni"] == 80 and z["yorum_sayisi"] == 2 and len(z["videolar"]) == 2  # tanıtımın oyları bölüme eklenir
AN = 1798304400  # 26.12.2026 20:00 İstanbul
def saatli(): k = kur(); open(f"{k}/videolar/001-deneme/YAYIN_SAATI", "w").write("2026-12-26 20:00\n"); return k
c, i = calistir(saatli(), Y, simdi=AN - 17 * 3600); assert not i and "26.12.2026 20:00" in c and "Sırada" in c   # saati gelmeden Meta'ya gidilmez
k = saatli(); c, i = calistir(k, Y, simdi=AN - 17 * 3600, tetik="schedule"); assert not i and not os.path.exists(f"{k}/videolar/son_durum.txt")  # boş kontrol kayıt yazmaz
k = saatli(); c, i = calistir(k, Y, simdi=AN - 20 * 60, tetik="schedule"); assert paylasti(i) == 1 and "bekleniyor" in c and "yayınlandı" in oku(k, "videolar/son_durum.txt")  # az kaldıysa bekler, atar
c, i = calistir(k, Y, simdi=AN + 900, tetik="schedule"); assert not paylasti(i)          # sonraki kontrol ikinci kez atmaz
c, i = calistir(saatli(), Y, simdi=AN + 3 * 3600); assert paylasti(i) == 1               # geç kalan kontrol de atar
k = kur(); open(f"{k}/videolar/001-deneme/YAYIN_SAATI", "w").write("yarın akşam"); c, i = calistir(k, Y); assert not i and "okunamadı" in c
print("Tamam: kilitler, onay, yayın saati, yapay zekâ etiketi, çift paylaşım koruması ve gizlilik çalışıyor.")
