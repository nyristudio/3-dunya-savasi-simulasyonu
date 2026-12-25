# KOMUTA SENDE · 3. Dünya Savaşı Simülasyonu

Takipçilerin Türkiye'yi yönettiği, her bölümü kararla ve merakla biten sinematik Instagram serisi.
Seri adı çalışma adıdır; değişirse `hikaye/sezon1.json` ve videodaki üst yazı değişir.

## Nasıl işliyor

1. Bölüm yayınlanır ve iki seçenekle biter (A / B).
2. Süre dolunca **Actions > Oyları say, kararı ver > Run workflow**.
3. Motor yorumları sayar (bir kişi bir oy, son yorumu geçerli; hiç oy yoksa ve iki yol aynı bölüme çıkıyorsa hikâye kararsız sürer), göstergeleri günceller, sonucu `hikaye/brifler/` içine yazar.
4. O brife göre sonraki bölüm hazırlanır.

YouTube ve TikTok'taki sayılar elle katılır: aynı ekrandaki `ek` kutusuna `A=12,B=7,begeni=340,takipci=25` gibi yazılır.

| Takipçi ne yapar | Oyunda ne olur |
|---|---|
| Beğeni | ORDU güçlenir. Beğeni gelmezse ordu her bölüm erir |
| Takip | ASKER sayısı (1 takip = 1 asker) |
| Yorum | EMİR: A ya da B oyu |
| Kaydetme / paylaşma | EKONOMİ / DİPLOMASİ (küçük katkı) |

```bash
python3 motor/karar.py goster     # ülkenin durumu, sıradaki karar
python3 motor/karar.py dene A     # A çıkarsa ülke ne hâle gelir (kaydetmez)
python3 motor/test_karar.py       # oy sayımı ve dallanma denemesi
```

## Hikâye nasıl ilerliyor

Her bölüm iki yola ayrılır, bazı bölümlerde yollar birleşir ama verilen kararlar unutulmaz: sonraki olaylar ve sezon sonu onlara göre değişir. Bu repo herkese açık olduğu için **gelecek bölümlerin hikâyesi burada durmaz**; yalnızca yayınlanan bölümler `hikaye/sezon1.json` içindedir.

## Instagram'ı bağlama

Bir kez yapılır. Telefondan tarayıcıyla olur; sayfalar dar gelirse "masaüstü sitesi"ni aç.

1. **Instagram:** Yeni hesabı aç, Ayarlar'dan profesyonel hesaba geç (İçerik Üreticisi ya da İşletme). Hesap herkese açık olsun.
2. **Meta:** developers.facebook.com > öbür serilerde kullandığın uygulama > Use cases > Manage messaging & content on Instagram > Customize > **API setup with Unified login** > Generate access tokens > **Add account** > yeni hesabın kullanıcı adı.
3. **Instagram (web):** Yeni hesapla gir, Settings > Website permissions > Apps and websites > **Tester invites** > kabul et.
4. **Meta:** Sayfayı yenile, yeni hesabın satırında **Generate token** > yeni hesapla giriş yap > izin ekranında yeni hesabı seç > Save. Çıkan anahtar yalnızca bir kez gösterilir, tamamını kopyala.
5. **GitHub:** Bu repo > Settings > Secrets and variables > Actions > New repository secret. Ad: `IG_ACCESS_TOKEN`, değer: anahtar. Anahtar başka hiçbir yere yazılmaz.
6. Kullanıcı adı `yayin/hesap.json` içine yazılır, sonra **Actions > Bölümü yayınla > Run workflow** içinde "Yalnızca bağlantıyı dene" seçilip denenir. Bu deneme hiçbir şey paylaşmaz.

## Otomatik paylaşım

- Bölüm klasörüne `KULLANICI_ONAYI` dosyası eklenince video, kapak ve açıklama kendiliğinden Reels olarak paylaşılır. Onaysız hiçbir bölüm gitmez.
- Klasöre `YAYIN_SAATI` dosyası konursa (İstanbul saati, örnek `2026-12-26 20:00`) bölüm o saatte kendiliğinden çıkar. Hemen yayınlamak için bu dosya silinir.
- Klasördeki `ORTAK` dosyasında adı yazan sayfa videoya ortak çağrılır; kabul edince aynı video iki profilde birden görünür (ikinci kopya atılmaz). @cizgikesitai adına kabul: karikatur-reels > Actions > Ortak davetini kabul et.
- Aynı bölümün tanıtımı (`001-tanitim` gibi) bölümle aynı numarayı taşır; altındaki A/B kararları bölümün oylarına eklenir.
- Yapay zekâ etiketi yüklerken açılır. Aynı bölüm iki kez paylaşılmaz. Paylaşım yalnızca `hesap.json` içindeki hesaba yapılır.
- Instagram videoyu repodan çektiği için repo herkese açık kalmalıdır. Bu yüzden takipçi adları, yorumlar ve gelecek bölümler buraya yazılmaz.
- Son sonuç: `videolar/son_durum.txt`. Deneme: `python3 yayin/test_yukle.py` (sahte Meta ile, gerçek hesaba dokunmaz).

## Kurallar

**2. bölümden itibaren geçerli (24.12.2026)**

- Ülkeler gizlenmez, açık adıyla geçer. Taraflar, bölümün yazıldığı günün gerçek diplomasi durumuna göre ayrılır; yazmadan önce güncel kaynaklara bakılır. "Kuzey" ve "Batı" yalnızca 1. bölümde kaldı.
- Hikâye tamamen özgündür. 1915 ve Çanakkale çağrışımı tekrar kullanılmaz, olayları kendimiz uydururuz.
- Olay örgüsü çetrefilli olur: ihanet, aşk ve özlem bölümlere yayılır, sezon uzatılır.
- Duygunun merkezi anne ve telefon sahnesidir; en çok etkileyen o oldu.
- 1. bölümün kalitesi tabandır, her bölüm merakla biter.
- Yeni bölüm yalnızca istendiğinde hazırlanır.

**Her bölümde**

- Gerçek liderlerin adı, yüzü ve ağzından söz kullanılmaz; liderler kurgusaldır ya da makamıyla anılır.
- Ekranın üstünde her karede SİMÜLASYON yazar, açıklamada kurgu ve yapay zekâ notu durur. Instagram'ın yapay zekâ etiketi de açıktır. Gerçek savaş haberi sanılmasın.
- Kan, ceset, gerçek saldırı görüntüsü yok.

Ses örnekleri: VSCO 2 Community Edition (CC0). Kıyı verisi: GSHHG. Gece ışıkları: NASA.
