# Ayberk İlbaş

Kişisel tanıtım sitem · My personal site: https://ayberkilbas00.github.io/

Statik bir site (HTML, CSS, JavaScript), Türkçe ve İngilizce. Derleme adımı yok.

- `index.html`: sayfanın tamamı (15 Aralık–6 Ocak arasında yılbaşı modu kendiliğinden açılır)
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
- `.github/workflows/site.yml`: her gönderimde bu denetimleri ve HTML doğrulamasını çalıştırır; `main` dalında denetim geçerse siteyi GitHub Pages'e yayınlar, geçmezse yayın durur

Bakım:

- `security.txt` içindeki `Expires` tarihini 2027-12-01'den önce yenile.
- Yeni yazı eklerken `index.html` içindeki yazı listesini, `feed.xml` ve `sitemap.xml` dosyalarını da güncelle.
- Bir yazı tipi ya da ikon değişirse `sw.js` içindeki `V` sürümünü artır.
- Şimdi sayfasını güncellerken sayfadaki "Son güncelleme" tarihini de değiştir.
- Şeref listesine kayıt eklemek için `tesekkurler/index.html` içindeki ilgili `<ol class="hof">` listesine bir `<li>` ekle; boş durum mesajı kendiliğinden gizlenir.

Sitede gizli bir mini CTF var. Başlamak için terminali aç (Ctrl + `) ve `ctf` yaz.
