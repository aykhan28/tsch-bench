---
name: agy-code-auditor
description: TSCH PoC (6TiSCH Simulator vs Contiki-NG/Cooja) için kaynak kod denetimi, çoklu dosya grep/arama, fonksiyon ve satır numarası çıkarımı ve büyük simülasyon log analizlerini Bash üzerinden `agy -p` CLI'ına devreder. repos/ veya experiments/ altındaki büyük içeriği okumak, aramak veya özetlemek gerektiğinde MUTLAKA kullanılır; doğrudan Read/grep ile Claude bağlamına dökmek yasaktır.
---

# agy-code-auditor — Token-ekonomik kod/log denetimi delegasyonu

Amaç: Claude Pro 5 saatlik kullanım limitini korumak. Ağır okuma işini `agy` yapar;
Claude yalnızca agy'nin ürettiği **kısa, yapılandırılmış ve doğrulanabilir** özeti okur.

## 1. Delegasyon Kuralı (ZORUNLU)

Aşağıdaki işler **ASLA** Claude bağlamına dosya okunarak yapılmaz; Bash üzerinden
`agy -p "..."` komutuna devredilir:

- `repos/contiki-ng/` ve `repos/6tisch-simulator/` içindeki her türlü büyük kod taraması
- Birden fazla dosyaya yayılan grep / arama / çapraz referans işlemleri
- Fonksiyon, sabit, makro, parametre konumu ve satır numarası çıkarımı
- `experiments/` altındaki büyük simülasyon logları (Cooja `COOJA.testlog`, 6TiSCH `*.dat`/JSON çıktıları vb.)

İzin verilen istisnalar (Claude doğrudan yapabilir):
- agy'nin `docs/` altına yazdığı özet dosyalarını okumak
- agy'nin raporladığı **tek bir** `dosya:başlangıç-bitiş` aralığını (≤ ~40 satır) doğrulama amaçlı `sed -n 'A,Bp'` ile okumak
- `docs/`, `scripts/`, `experiments/*/config` gibi küçük, kendi yazdığımız dosyalar

## 2. Çağrı Şablonu ve Sıkı Çıktı Formatı

Her `agy` çağrısı çalışma dizini `~/tsch_poc_workspace` iken yapılır ve istem
**her zaman** aşağıdaki çıktı sözleşmesini içerir:

```bash
cd ~/tsch_poc_workspace && agy -p "
GÖREV: <tek cümlelik net görev>
KAPSAM: <dizin/dosya yolları, ör. repos/contiki-ng/os/net/mac/tsch/>
ÇIKTI SÖZLEŞMESİ:
- Yalnızca yapılandırılmış Markdown tablo VEYA JSON döndür; giriş/sonuç cümlesi yazma.
- Her bulgu şu alanları içersin: file (repo köküne göre yol), symbol (fonksiyon/makro/sınıf adı),
  lines (GERÇEK 'dosya_yolu:baslangic-bitis'), summary (≤ 2 cümle teknik özet), tag.
- Satır numaralarını dosyayı gerçekten okuyarak/grep -n ile belirle; tahmin etme.
  Bulamadığın şey için 'NOT FOUND' yaz, asla uydurma.
- Kod alıntısı gerekiyorsa en fazla 5 satır, birebir kopya.
- tag alanı: [VERIFIED] (koddan doğrulandı), [LITERATURE-SUPPORTED], [HYPOTHESIS], [PROPOSED].
- Cooja/Contiki-NG'yi 'physical ground truth' olarak nitelendirme; 'high-fidelity reference simulator' de.
- Sonucu ayrıca docs/tmp/<konu>_<YYYYMMDD>.md dosyasına yaz ve son satırda yalnızca o yolu bildir.
" 2>&1 | tail -n 80
```

Kurallar:
- Çıktıyı her zaman `| tail -n 80` (veya `head`) ile sınırla; tam sonuç `docs/tmp/` altındaki dosyadadır.
- Büyük görevleri alt görevlere böl (ör. bir çağrıda yalnızca `tsch-schedule.c`, bir çağrıda `SimEngine.py`).
- JSON istendiğinde şema:
  `[{"file":"...","symbol":"...","lines":"path:12-48","summary":"...","tag":"[VERIFIED]"}]`
- Kalıcı belgelere (`docs/source_code_audit.md`, `docs/mathematical_models.md`) yalnızca Claude'un
  doğruladığı bulgular aktarılır; `docs/tmp/` geçici çalışma alanıdır.

## 3. Bilimsel Doğruluk ve Etiketleme (ZORUNLU)

- **Asla** satır numarası, kod alıntısı, parametre değeri veya deney sonucu uydurma.
  agy çıktısındaki kritik bir satır aralığı tezde kullanılacaksa, Claude bunu
  `sed -n 'A,Bp' <dosya>` ile tek seferlik doğrular; tutmuyorsa bulgu `[HYPOTHESIS]`'e düşürülür
  veya atılır ve agy yeniden çalıştırılır.
- Her teknik bulgu tam olarak bir etiket taşır:
  - `[VERIFIED]` — kaynak kodda (commit hash `docs/VERSIONS.md`'de) satır aralığıyla doğrulandı
  - `[LITERATURE-SUPPORTED]` — atıf yapılabilir bir yayına/RFC'ye dayanıyor (kaynak belirtilir, ör. RFC 8180, IEEE 802.15.4-2015)
  - `[HYPOTHESIS]` — henüz doğrulanmamış çıkarım veya beklenti
  - `[PROPOSED]` — çerçeve/metodoloji için tasarım önerisi
- Terminoloji: Cooja / Contiki-NG **asla** "physical ground truth" olarak anılmaz;
  her zaman **"high-fidelity reference simulator"** ifadesi kullanılır. agy çıktısında
  yanlış ifade görülürse düzeltilerek aktarılır.
- Deney sonuçları yalnızca `experiments/` altındaki gerçek ham çıktılardan türetilir;
  dosya yolu ve (varsa) seed/konfigürasyon referansı verilir.

## 4. Hata Durumları

- `agy` bulunamazsa / hata verirse: işi Claude bağlamına okuyarak telafi ETME.
  Kullanıcıya hatayı (son ~20 satır) bildir ve talimat bekle.
- agy çıktısı sözleşmeye uymuyorsa (serbest metin, eksik `lines` alanı): aynı istemi
  "ÇIKTI SÖZLEŞMESİ'ne uymadın; yalnızca tablo/JSON döndür" ekiyle bir kez yeniden çalıştır.
