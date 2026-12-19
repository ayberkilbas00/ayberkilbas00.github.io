# Ayberk İlbaş

Kişisel tanıtım sitem · My personal site: https://ayberkilbas00.github.io/

Statik bir site (HTML, CSS, JavaScript), Türkçe ve İngilizce. Derleme adımı yok.

- `index.html`: sayfanın tamamı
- `yazilar/`: yazılar; `feed.xml`: RSS beslemesi
- `tesekkurler/`: şeref listesi (açık bildirenler ve CTF'i bitirenler)
- `.well-known/security.txt`: güvenlik açığı bildirimi için iletişim (RFC 9116)
- `fonts/`: Inter ve Sora yazı tipleri (SIL Open Font License 1.1, lisans metinleri klasörde)
- `sw.js`, `manifest.webmanifest`, `icon-*.png`: çevrimdışı mod ve ana ekrana ekleme
- `ayberk-ilbas.vcf`: dijital kartvizit
- `og-kart.jpg`: paylaşım kartı görseli
- `tools/csp.py`: satır içi bir betik değişince CSP özetlerini günceller (`python tools/csp.py`)

Bakım:

- `security.txt` içindeki `Expires` tarihini 2027-12-01'den önce yenile.
- Yeni yazı eklerken `index.html` içindeki yazı listesini, `feed.xml` ve `sitemap.xml` dosyalarını da güncelle.
- Bir yazı tipi ya da ikon değişirse `sw.js` içindeki `V` sürümünü artır.
- Şeref listesine kayıt eklemek için `tesekkurler/index.html` içindeki ilgili `<ol class="hof">` listesine bir `<li>` ekle; boş durum mesajı kendiliğinden gizlenir.

Sitede gizli bir mini CTF var. Başlamak için terminali aç (Ctrl + `) ve `ctf` yaz.
