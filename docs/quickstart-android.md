# Android’den çalıştırma ve GitHub’a yükleme

[Türkçe ana sayfa](../README.tr.md) · [Komutlar](usage.tr.md) · [GitHub iş akışları](github.md)

## 1. Termux ile arşivi aç

Arşiv telefonun **İndirilenler** klasöründeyse aşağıdaki komutları tek tek çalıştır. Termux depolama erişimi istediğinde yalnızca bu işlem için gerekli izni ver.

```sh
pkg install python unzip
termux-setup-storage
ls "$HOME/storage/downloads"
```

Aşağıdaki klasör adı zaten kullanılıyorsa boş bir klasör adı seç. İndirilen dosyanın sonuna `(1)` eklendiyse komutta dosya adını buna göre değiştir.

```sh
mkdir "$HOME/flex-oss-guardian"
cd "$HOME/flex-oss-guardian"
unzip -n "$HOME/storage/downloads/FLEX-OSS-Guardian.zip"
ls -a
python --version
```

Aynı dizinde `README.md`, `pyproject.toml`, `flex_guardian`, `.github` ve `.gitignore` görünmeli. Python 3.11 veya daha yeni bir sürüm gerekli.

## 2. İnternetsiz dene

```sh
python -m flex_guardian demo --lang tr
python -m unittest discover
python -m flex_guardian scan . --lang tr
```

Örnek taramada altı uyarı görmen normal. Testlerin sonunda `OK` beklenir. Kendi projen için son komuttaki noktayı o klasörün yoluyla değiştir.

Telefonda tarayıcıyla açabileceğin örnek bir rapor için aşağıdaki komutu kullan. Aynı dosya varsa farklı bir ad seç.

```sh
python -m flex_guardian demo --lang tr -f html -o "$HOME/storage/downloads/guardian-ornek.html"
```

Pydroid 3 kullanıyorsan arşivi dosya yöneticisiyle açıp Pydroid terminalinde proje dizinine geç. `python --version` en az 3.11 ise aynı Python komutlarını deneyebilirsin. Tek tek modül dosyalarını oynat düğmesiyle çalıştırma.

## 3. Yeni bir GitHub deposu oluştur

Bu bölüm isteğe bağlıdır. Yalnızca denemek için GitHub hesabı gerekmez. Aşağıdaki adımlar Termux ve GitHub CLI içindir. Yeni bir depo oluşturacaksan GitHub sitesinde önceden depo açmana gerek yok.

```sh
pkg install git gh
gh auth login --hostname github.com --git-protocol https --web --scopes workflow
gh auth setup-git --hostname github.com
gh auth status
```

Giriş kodunu yalnızca GitHub’ın resmî cihaz doğrulama sayfasında kullan. Hesap bilgilerini veya giriş kodlarını sohbetlere yapıştırma. Ortak bir cihazda oturumu açık bırakma.

Hâlâ yalnızca bu projenin dosyalarını içeren klasörde olduğunu kontrol et. Aşağıdaki komutlar yerel Git kaydı hazırlar. Git kimliğin zaten ayarlıysa iki `git config` satırını atlayabilirsin. Aksi halde örnek ad ve adresi kendi yayımlamak istediğin Git bilgilerinle değiştir. GitHub **Settings → Emails** sayfasındaki gizli e-posta adresini kullanabilirsin.

```sh
pwd
ls -a
git init -b main
git config user.name "GITHUB_KULLANICI_ADIN"
git config user.email "GITHUB_NOREPLY_ADRESIN"
git add .
git status --short
git ls-files .github/workflows
```

Dört iş akışı dosyası görünmeli. Listede kişisel dosya, parola, gerçek `.env`, özel rapor veya arşiv varsa devam etme. Listeyi kontrol ettikten sonra ilk yerel kaydı al.

```sh
git commit -m "Add FLEX OSS Guardian v1.0.0"
```

**Sonraki komut herkese açık bir depo oluşturur ve dosyaları internette yayımlar.** Hazırsan çalıştır. Önce gizli tutmak istiyorsan `--public` yerine `--private` seç.

```sh
gh repo create flex-oss-guardian --public --source=. --remote=origin --push
```

Bu isimde bir uzak depon zaten varsa yeni depo oluşturma komutunu kullanma. Mevcut boş bir depoya göndermek için onun GitHub **Code → HTTPS** adresini kopyalayıp `git remote add origin "DEPO_ADRESI"` komutunda kullan. Ardından `git push -u origin main` çalıştır. Dolu veya geçmişi farklı bir depoya zorla gönderim yapma.

## 4. Son kontrol

GitHub’da kaynak klasörleri ile README doğrudan görünmeli. **Actions** sekmesinden test ve tarama sonuçlarını kontrol et. ZIP’i tek dosya olarak yüklediysen GitHub iş akışlarını arşivin içinden başlatamaz. Gizli klasörler bazı telefon dosya seçicilerinde görünmeyebilir.

[GitHub CLI oturum açma](https://cli.github.com/manual/gh_auth_login) · [GitHub CLI depo oluşturma](https://cli.github.com/manual/gh_repo_create) · [Tarayıcıdan yükleme](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)
