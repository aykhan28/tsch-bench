# GitHub Pages'te leaderboard'u yayınlama

Leaderboard tek bir statik HTML dosyasıdır. Bütün veriler (sıralama satırları, vaka çalışmaları ve Paper Metric Translator modeli) dosyanın içine gömülüdür. Harici bir sunucuya, API'ye ya da CDN'e ihtiyaç yoktur; sayfa `file://` üzerinden de açılır.

## 1. Sayfayı üret

```bash
python3 benchmark/case_studies/analyze_case_studies.py     # yalnızca vaka sonuçları değiştiyse (~3,5 dk)
python3 benchmark/leaderboard/build_leaderboard.py --pages
```

`--pages` iki dosya üretir:
- `benchmark/leaderboard/index.html` dosyasının birebir kopyası olan `docs/index.html`,
- boş `docs/.nojekyll` dosyası. Bu dosya Jekyll işlemesini kapatır; böylece `docs/*.md` dosyaları siteyi bozmaz.

## 2. Yayınla — Seçenek A (önerilen): `main` dalının `/docs` klasörü

1. Depoyu GitHub'a gönder. Bu depoda henüz uzak (remote) tanımlı değil:
   ```bash
   git remote add origin git@github.com:<kullanıcı>/<depo>.git
   git push -u origin main --tags
   ```
2. GitHub'da **Settings → Pages → Build and deployment** bölümüne git. *Source* olarak **Deploy from a branch** seç, *Branch* olarak **`main`** ve **`/docs`** seç, ardından **Save**'e bas.
3. Birkaç dakika sonra sayfa `https://<kullanıcı>.github.io/<depo>/` adresinde yayında olur.

Sekmelere doğrudan bağlantı verebilirsin: `#cs` vaka çalışmalarını, `#tr` Paper Metric Translator'ı açar.

## 3. Yayınla — Seçenek B: Kök dizindeki `index.html`

Pages kaynağı olarak `main` / `(root)` seçilirse, sayfayı köke kopyala:

```bash
cp benchmark/leaderboard/index.html index.html && touch .nojekyll
```

Bu kopya üretim betiğiyle otomatik güncellenmez. Leaderboard her yeniden üretildiğinde kopyalama adımını tekrarlaman gerekir.

## 4. Kontrol listesi

- `cmp docs/index.html benchmark/leaderboard/index.html` komutu bir çıktı vermemeli (iki dosya aynı olmalı).
- Sayfa yüklendiğinde üç sekme görünmeli: **Leaderboard**, **Case studies**, **Paper Metric Translator**. Ranking mode seçici dört seçenek göstermeli.
- **Gizlilik:** Sayfa herkese açık olur. Gömülü veriler yalnızca benchmark sonuçlarını içerir; ham loglar, yerel yollar ve kişisel veriler yoktur. Senaryo tanımındaki göreli dosya yolları sayfada görünmez.
- Depo özel ise, Pages yalnızca GitHub'ın ilgili planlarında yayınlanabilir. Yayınlanan sayfa yine de herkese açık olur.
