# FLEX OSS Guardian

[English](README.md) · [Türkçe kullanım](docs/usage.tr.md) · [Android ve GitHub yüklemesi](docs/quickstart-android.md) · [Kurallar](docs/rules.md)

GitHub’a kod gönderirken yanlışlıkla paylaşılan gizli değerleri, eksik ortam ayarlarını ve bağımlılık hatalarını fark etmeye yardımcı olur. Tek bir klasörü tarayabilir veya iki sürüm arasında yalnızca yeni bulguları gösterebilirsin.

**Python 3.11 ve üzeri · 20 kontrol · Ek çalışma paketi yok · MIT lisansı**

## İlk deneme

Arşivi boş bir klasöre çıkar. `pyproject.toml` ile `flex_guardian` klasörünün yan yana olduğu dizinde şu komutu çalıştır.

```sh
python -m flex_guardian demo --lang tr
```

Örnek, bellekte beş dosya oluşturur. Beklenen sonuç bir yüksek, dört orta ve bir düşük önemde bulgudur. Örnek modunda çıkış kodu varsayılan olarak `0` olur.

| Konum | Bulgu | Yapılacak işlem |
| --- | --- | --- |
| `bot.py:3` | `ENV001` | Eksik ortam değişkeninin adını `.env.example` dosyasına ekle. Değerini boş bırak. |
| `bot.py:4` | `PY001` | Gizli değeri ekrana yazan satırı kaldır. |

Kendi projen için aşağıdaki ilk komutta `../botum` yerine taramak istediğin klasörün yolunu yaz. İkinci komut eski ve yeni klasörleri karşılaştırır.

```sh
python -m flex_guardian scan ../botum --lang tr
python -m flex_guardian review ../eski ../yeni --lang tr
python -m flex_guardian rules --lang tr
```

Komutu güvendiğin Guardian klasöründen çalıştır. Hedefteki betikler ve kurulum dosyaları çalıştırılmaz. Tarama sırasında internet, API anahtarı veya GitHub hesabı gerekmez.

## Telefonda açılabilen rapor

```sh
python -m flex_guardian demo --lang tr -f html -o ornek.html
```

`ornek.html` dosyasını tarayıcıyla aç. Aynı adla ikinci kez çıktı yazılmaz. Yeni bir dosya adı seç. Diğer biçimler `text`, `json`, `markdown` ve `sarif`.

## Hangi bulgu yeni sayılır?

Kodun başına yorum eklemek eski bir uyarının satır numarasını değiştirebilir. Dosyanın yolu, kuralı ve ilgili içerik aynıysa uyarı önceki sürümle eşleşir. Aynı uyarının ikinci kopyası, değişen bir gizli değer veya dosya adındaki değişiklik yeni bulgu oluşturabilir.

Bir dosyadaki değişiklik başka bir dosyayı etkileyebilir. Örneğin şablondan bir değişkeni silersen, değişmemiş bir Python dosyasında `ENV001` uyarısı çıkabilir. Bu yüzden iki klasör de taranır.

## Çıkış kodları

| Kod | Anlamı |
| --- | --- |
| `0` | Tarama tamamlandı ve seçilen eşik aşılmadı veya yalnızca raporlama seçildi. |
| `1` | En az bir bulgu seçilen önem düzeyine ulaştı. Rapor oluşturuldu. |
| `2` | Tarama eksik kaldı, komut hatalı veya dosya okunamadı / yazılamadı. |

## Sınırlar

Araç belirli kalıpları inceler. Yanlış alarm verebilir veya bazı sorunları kaçırabilir. Git geçmişini taramaz, anahtarları denemez ve güncel güvenlik açığı veritabanlarına bağlanmaz. Raporlarda kaynak satırları ve eşleşen değerler yer almaz. Dosya yolları göründüğü için raporu paylaşmadan önce kontrol et.

[Android’den kurulum ve yükleme](docs/quickstart-android.md) · [Ayarlar ve komutlar](docs/usage.tr.md) · [GitHub iş akışları](docs/github.md) · [MIT lisansı](LICENSE)
