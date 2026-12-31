# Türkçe kullanım kılavuzu

[Ana sayfa](../README.tr.md) · [Android ve GitHub](quickstart-android.md) · [English](usage.md)

Kaynak klasöründe `python -m flex_guardian` kullan. Windows’ta Python 3.12 yüklüyse `py -3.12 -m flex_guardian` da çalışır. Sanal ortam kullanıyorsan proje kökünde `python -m pip install .` komutuyla `flex-guardian` komutunu kurabilirsin. Kurulum araçlarını indirmek için internet gerekebilir.

## Hızlı deneme

```sh
python -m flex_guardian demo --lang tr
python -m flex_guardian rules --lang tr
python -m flex_guardian scan --lang tr --help
```

Tarama işlemini Guardian klasöründen başlat. Hedef proje klasörünü komuta ekle. Yolda boşluk varsa çift tırnak kullan.

```sh
python -m flex_guardian scan "../Bot Projem" --lang tr
python -m flex_guardian review ../eski ../yeni --lang tr --fail-on medium
```

`review` ilk klasörü eski, ikinciyi yeni sürüm sayar. Her iki klasörü baştan tarar. Eski bulguların sayısını gösterir ve yeni bulguları tek tek listeler. Satırı taşınan aynı uyarı çoğu durumda yeniden sayılmaz. Dosya adı değişirse yeni uyarı çıkabilir.

## Ayarlar

[Örnek ayar dosyasını](../guardian.example.toml) düzenleyebilir veya ayrı bir kopyasını kullanabilirsin.

```toml
[guardian]
fail_on = "high"
max_kib = 1024
max_files = 20000
exclude = ["vendor/*", "generated/*"]
disable = []
```

```sh
python -m flex_guardian scan ../bot --config guardian.example.toml --lang tr
python -m flex_guardian scan ../bot --lang tr --exclude "*.log" --max-kib 2048
```

Ayar dosyası yalnızca `--config` ile okunur. Güvendiğin bir dosyayı seç. Komut satırındaki tek değerler ayar dosyasını geçersiz kılar. `--exclude` kuralları listeye eklenir.

| Seçenek | İşlev |
| --- | --- |
| `--fail-on low` | Her bulguda 1 döndürür. |
| `--fail-on medium` | Orta veya yüksek bulguda 1 döndürür. |
| `--fail-on high` | Yüksek bulguda 1 döndürür. Normal taramanın varsayılanıdır. |
| `--fail-on never` | Yalnızca rapor üretir. Eksik tarama yine 2 döndürür. |
| `--max-kib` | Dosya başına 1–4096 KiB aralığında sınır. |
| `--max-files` | Klasör ağacı başına 1–100000 dosya aralığında sınır. |
| `--exclude` | Kökten başlayan göreli yola göre dışlar. Birden çok kullanılabilir. |

Yollar `/` ile yazılır. Eşleşme büyük ve küçük harfe duyarlıdır. `*` dizin ayırıcısını da kapsar. `disable` içine yalnızca gerçekten devre dışı bırakmak istediğin kural kimliklerini ekle. Bilinmeyen bir kural, ayar veya hatalı veri tipi 2 döndürür.

## Raporu kaydetme

```sh
python -m flex_guardian demo --lang tr -f html -o deneme.html
python -m flex_guardian scan ../bot --lang tr -f json -o sonuc.json
python -m flex_guardian review ../eski ../yeni --lang tr -f markdown -o inceleme.md
```

Çıktı dosyası önceden varsa farklı bir ad seç. `-o` var olan dosyanın üzerine yazmaz. Klasörün önceden oluşturulmuş olması gerekir. Raporu taranan klasörün dışında tutabilirsin.

Terminal, HTML ve Markdown görünümü ilk 300 bulguyu ve ilk 300 tanı mesajını gösterir. JSON ve SARIF işleme sınırına kadar toplanan bütün sonuçları içerir. Kaynak kod ve eşleşen değerler rapora yazılmaz. Dosya adları ve yolları görünür.

## Sonuç eksikse

- `2` kodunda raporun altındaki tanılara bak. Dosya boyutu, okuma izni, bozuk `package.json` veya Python söz dizimi buna neden olabilir.
- UTF-8, BOM içeren UTF-8 ve BOM içeren UTF-16 desteklenir. Standart ikili dosyalar ve sembolik bağlantılar atlanır.
- Depo geçmişi, sanal ortamlar, `node_modules` ve derleme klasörleri varsayılan kapsamın dışındadır. `.gitignore` girdileri gizli değer kontrolünü kapatmaz.
- Bir sürümde en fazla 256 MiB okunur. Dizin derinliği 80, giriş sayısı 150.000 ve toplanan bulgu sayısı 10.000 ile sınırlıdır. Bir dosya en fazla 100.000 satır, her satır 32.768 karakter olabilir.

Gerçek bir anahtarın paylaşıldığını fark edersen ilgili sağlayıcıdan o anahtarı iptal edip yenile. Sadece son sürümden silmek önceki commit’leri değiştirmez.
