"""Rule identifiers, severity, and remediation in both supported languages."""

from .model import Rule

RULES = (
    Rule(
        "SEC001",
        "high",
        (
            "Possible embedded secret",
            "Remove the value, rotate it if exposed and load it from a secret store.",
        ),
        (
            "Kodda olası gizli değer",
            "Değeri kaldır. Paylaşıldıysa yenile ve bir gizli bilgi deposundan oku.",
        ),
    ),
    Rule(
        "SEC002",
        "high",
        (
            "Private key header",
            "Remove the key from the repository. Replace the key pair if it was exposed.",
        ),
        ("Özel anahtar başlığı", "Anahtarı depodan çıkar. Paylaşıldıysa anahtar çiftini yenile."),
    ),
    Rule(
        "SEC003",
        "high",
        (
            "Credentials in a URL",
            "Remove authentication data from the URL. Rotate any exposed credential.",
        ),
        (
            "URL içinde oturum bilgisi",
            "Oturum bilgilerini adresten kaldır. Açığa çıkan parolayı yenile.",
        ),
    ),
    Rule(
        "SEC004",
        "high",
        ("Possible service token", "Check the original file privately and revoke any exposed token."),
        ("Olası servis belirteci", "Dosyayı özel olarak kontrol et. Açığa çıkan belirteci iptal et."),
    ),
    Rule(
        "PY001",
        "high",
        (
            "Sensitive variable sent to a log",
            "Log a status flag instead of the value. Review stored logs privately.",
        ),
        (
            "Hassas değişken günlüğe yazılıyor",
            "Yalnızca durum bilgisini kaydet. Eski günlükleri özel olarak incele.",
        ),
    ),
    Rule(
        "PY002",
        "medium",
        ("Application debug mode enabled", "Keep debug mode off outside local development."),
        ("Uygulamada hata ayıklama açık", "Yerel geliştirme ortamı dışında hata ayıklamayı kapat."),
    ),
    Rule(
        "ENV001",
        "low",
        (
            "Undocumented environment variable",
            "Add the variable name to the root .env.example with a blank or safe placeholder.",
        ),
        (
            "Belgelenmemiş ortam değişkeni",
            "Kökteki .env.example dosyasına değişkeni boş veya örnek bir değerle ekle.",
        ),
    ),
    Rule(
        "ENV002",
        "medium",
        (
            "Environment file without an ignore entry",
            "Check whether the file is tracked. Exclude local environment files and keep a sanitized template.",
        ),
        (
            "Ortam dosyası için dışlama kuralı bulunamadı",
            "Dosyanın Git kaydını kontrol et. Yerel ortam dosyalarını dışla ve temiz bir şablon tut.",
        ),
    ),
    Rule(
        "DEP001",
        "medium",
        (
            "Floating Python requirement",
            "Use a reviewed exact application pin or a reproducible lock file.",
        ),
        (
            "Python bağımlılığının sürümü sabit değil",
            "Uygulama için doğrulanmış bir sürüm veya kilit dosyası kullan.",
        ),
    ),
    Rule(
        "DEP002",
        "high",
        ("Unencrypted package source", "Choose a verified HTTPS package source."),
        ("Şifrelenmemiş paket kaynağı", "Doğrulanmış bir HTTPS paket kaynağı seç."),
    ),
    Rule(
        "DEP003",
        "medium",
        (
            "Package host marked as trusted",
            "Review the index certificate and remove the trusted-host exception.",
        ),
        (
            "Paket sunucusu güvenilir olarak işaretlenmiş",
            "Paket kaynağının sertifikasını incele ve trusted-host istisnasını kaldır.",
        ),
    ),
    Rule(
        "DEP004",
        "medium",
        (
            "Dependency follows a moving Git reference",
            "Review the source and pin the dependency to a full commit ID.",
        ),
        (
            "Bağımlılık değişebilen bir Git başvurusuna bağlı",
            "Kaynağı incele ve bağımlılığı tam commit kimliğine sabitle.",
        ),
    ),
    Rule(
        "JS001",
        "medium",
        (
            "Open-ended JavaScript dependency",
            "Choose a reviewed version range and commit the application lock file.",
        ),
        (
            "JavaScript bağımlılığının sürümü sınırsız",
            "İncelenmiş bir sürüm aralığı seç ve uygulamanın kilit dosyasını ekle.",
        ),
    ),
    Rule(
        "JS002",
        "low",
        (
            "Private package can be published",
            "For internal applications, set private to true in package.json.",
        ),
        (
            "Dahili paket yayımlanabilir",
            "Dahili uygulamada package.json içindeki private alanını true yap.",
        ),
    ),
    Rule(
        "CI001",
        "medium",
        (
            "Action is not pinned to a commit",
            "Verify the upstream commit and use its full SHA. Keep the tag as a comment.",
        ),
        (
            "Action bir commit’e sabitlenmemiş",
            "Kaynak depodaki tam SHA değerini kullan. Sürüm etiketini yorumda tut.",
        ),
    ),
    Rule(
        "CI002",
        "high",
        (
            "Workflow requests write-all",
            "Default to read-only permissions. Grant only the scopes each job needs.",
        ),
        (
            "İş akışı tüm yazma yetkilerini istiyor",
            "Varsayılanı salt okunur yap. Her işe yalnızca gerekli yetkileri ver.",
        ),
    ),
    Rule(
        "CI003",
        "medium",
        (
            "Checkout keeps repository credentials",
            "Set persist-credentials to false unless this job must push changes.",
        ),
        (
            "Checkout depo kimlik bilgilerini saklıyor",
            "Bu iş depoya yazmayacaksa persist-credentials değerini false yap.",
        ),
    ),
    Rule(
        "CTR001",
        "medium",
        ("Floating base image", "Select a reviewed tag or an immutable image digest."),
        ("Konteyner taban imajı sabit değil", "İncelenmiş bir etiket veya sabit imaj özeti seç."),
    ),
    Rule(
        "CTR002",
        "medium",
        (
            "Final container user is explicitly root",
            "Switch to an unprivileged user after setup when the image supports it.",
        ),
        (
            "Konteynerin son kullanıcısı açıkça root",
            "İmaj destekliyorsa kurulumdan sonra yetkileri sınırlı bir kullanıcıya geç.",
        ),
    ),
    Rule(
        "CTR003",
        "high",
        (
            "Secret-like build argument or environment key",
            "Use a build secret mount or inject the value at runtime.",
        ),
        (
            "Derleme sırasında hassas değişken tanımlanmış",
            "Derleme sırrı bağla veya değeri çalışma anında sağla.",
        ),
    ),
)

BY_ID = {rule.id: rule for rule in RULES}
