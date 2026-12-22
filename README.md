# Ayberk İlbaş

Kişisel tanıtım sitem · My personal site: https://ayberkilbas00.github.io/

Statik bir site (HTML, CSS, JavaScript), Türkçe ve İngilizce. Derleme adımı yok.

- `index.html`: sayfanın tamamı (15 Aralık–6 Ocak arasında yılbaşı modu kendiliğinden açılır). Ctrl + K komut paletini açar; sayfanın altındaki "Röntgen" bağlantısı sayfanın ölçümlerini gösterir. Tema, ziyaretçi seçmediyse saatine göre değişir (gündüz Şafak, akşam ve gece Gece).
- Kapaktaki yıldızlar gerçek: parlak yıldızların J2000 konumları, sayfanın açıldığı ana ve İzmir'e göre çizilir. Aurora fare, dokunma ve kaydırmayla dalgalanır. Cam küre (QSGAI logosu) sürüklenince döner, tıklanınca içinde kar yağar. Hepsi `index.html` içindeki WebGL ve canvas koduyla çizilir.
- Sayfada menü çubuğu yok, yerine Büyük Kepçe var: yedi yıldızı yedi bölüme gider. Kapakta küreyi taşır, sayfa kayınca küçülüp nerede olunduğunu gösterir, tıklanınca bütün gökyüzünü kaplar. Biçimi gerçek yıldız koordinatlarından gelir, ekrandaki yeri gelmez.
- `yazilar/`: yazılar (Türkçe ve İngilizce, her yazının kendi `og.jpg` paylaşım kartı var); `feed.xml`: RSS beslemesi
- `simdi/`: Şimdi sayfası, şu sıralar neyle uğraştığım
- `404.html`: bulunamayan sayfalar için özel sayfa
- `tesekkurler/`: şeref listesi (açık bildirenler ve CTF'i bitirenler)
- `.well-known/security.txt`: güvenlik açığı bildirimi için iletişim (RFC 9116)
- `fonts/`: Inter ve Sora yazı tipleri (SIL Open Font License 1.1, lisans metinleri klasörde)
- `sw.js`, `manifest.webmanifest`, `icon-*.png`: çevrimdışı mod ve ana ekrana ekleme
- `ayberk-ilbas.vcf`: dijital kartvizit
- `og-kart.jpg`: paylaşım kartı görseli; `img/imza-amblem.png`: e-posta imzasındaki amblem
- `tools/csp.py`: satır içi bir betik değişince CSP özetlerini günceller (`python tools/csp.py`)
- `tools/check.py`: bağlantıları, dosyaları, site haritasını ve beslemeyi denetler (`python tools/check.py`)
- `tools/links.py`: dış bağlantıları ve canlı sitenin temel adreslerini denetler (`python tools/links.py`)
- `tools/lh.py`: Lighthouse raporlarını özetler, önceki yayınla karşılaştırır ve `lighthouse.json` dosyasını yazar
- `.github/workflows/site.yml`: her gönderimde bu denetimleri, HTML doğrulamasını ve Lighthouse ölçümünü çalıştırır; `main` dalında denetim geçerse siteyi GitHub Pages'e yayınlar, geçmezse yayın durur. Ölçüm sonucu `lighthouse.json` olarak siteyle birlikte yayınlanır ve röntgen modunda görünür. robots.txt denetimi yalnızca ana sayfada yapılır: Lighthouse bu dosyayı sayfanın CSP'siyle indirdiği için `connect-src` içermeyen alt sayfalarda indirme engellenir
- `.github/workflows/bakim.yml`: her pazartesi sabahı CSP özetlerini, `security.txt` süresini, dış bağlantıları ve canlı siteyi denetler
- `.github/dependabot.yml`: GitHub Actions sürümlerini haftada bir denetler ve güncelleme için çekme isteği açar
- `.github/SECURITY.md`: güvenlik açığı bildirme yolu (Türkçe ve İngilizce)

Bakım:

- `security.txt` içindeki `Expires` tarihini 2027-12-01'den önce yenile (haftalık bakım 60 gün kala uyarır, 30 gün kala hata verir).
- Yeni yazı eklerken `index.html` içindeki yazı listesini, `feed.xml` ve `sitemap.xml` dosyalarını da güncelle.
- Bir yazı tipi ya da ikon değişirse `sw.js` içindeki `V` sürümünü artır.
- Şimdi sayfasını güncellerken sayfadaki "Son güncelleme" tarihini de değiştir.
- Şeref listesine kayıt eklemek için `tesekkurler/index.html` içindeki ilgili `<ol class="hof">` listesine bir `<li>` ekle; boş durum mesajı kendiliğinden gizlenir.

Sitede gizli bir mini CTF var. Başlamak için terminali aç (Ctrl + `) ve `ctf` yaz.
