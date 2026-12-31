"""Static UI messages. Machine-readable keys stay stable across languages."""

from .model import Language, Report

MESSAGES = {
    "scan": ("Repository scan", "Depo taraması"),
    "review": ("New findings", "Yeni bulgular"),
    "demo": ("Sample scan", "Örnek tarama"),
    "rules": ("Check catalog", "Kural listesi"),
    "high": ("High", "Yüksek"),
    "medium": ("Medium", "Orta"),
    "low": ("Low", "Düşük"),
    "never": ("Report only", "Yalnızca raporla"),
    "scanned": ("Files checked", "Taranan dosya"),
    "ignored": ("Excluded entries", "Dışlanan öğe"),
    "binary": ("Binary files", "İkili dosya"),
    "links": ("Links skipped", "Atlanan bağlantı"),
    "changed": ("Changed files", "Değişen dosya"),
    "existing": ("Existing findings", "Önceki bulgu"),
    "removed": ("No longer found", "Artık görülmeyen"),
    "baseline_scanned": ("Base files checked", "Eski sürümde taranan dosya"),
    "base": ("Base", "Önceki"),
    "head": ("Head", "Yeni"),
    "threshold": ("Failure threshold", "Hata eşiği"),
    "done": ("Scan complete", "Tarama tamamlandı"),
    "pass": ("Check passed", "Kontrol geçti"),
    "fail": ("Threshold reached", "Hata eşiğine ulaşıldı"),
    "partial": ("Incomplete scan", "Tarama tamamlanamadı"),
    "clean": ("No findings in the files checked.", "Taranan dosyalarda bulgu yok."),
    "none_new": ("No new findings in the files checked.", "Taranan dosyalarda yeni bulgu yok."),
    "rule": ("Rule", "Kural"),
    "severity": ("Severity", "Önem"),
    "location": ("Location", "Konum"),
    "finding": ("Finding", "Bulgu"),
    "action": ("Suggested action", "Önerilen işlem"),
    "notice": (
        "Follow up on skipped files before relying on the result.",
        "Sonucu kullanmadan önce atlanan dosyaları kontrol et.",
    ),
    "read": ("Could not read this entry.", "Bu öğe okunamadı."),
    "size": ("File exceeds the configured size limit.", "Dosya boyut sınırını aşıyor."),
    "encoding": ("Unsupported text encoding.", "Desteklenmeyen metin kodlaması."),
    "line_limit": (
        "Too many lines or an unusually long line.",
        "Çok fazla satır veya çok uzun bir satır var.",
    ),
    "depth": ("Directory nesting limit reached.", "Dizin derinliği sınırına ulaşıldı."),
    "entry_limit": ("Directory entry limit reached.", "Dizin öğesi sınırına ulaşıldı."),
    "file_limit": ("File count limit reached.", "Dosya sayısı sınırına ulaşıldı."),
    "volume": ("Total input size limit reached.", "Toplam veri sınırına ulaşıldı."),
    "finding_limit": ("Finding limit reached.", "Bulgu sınırına ulaşıldı."),
    "syntax": ("Could not parse Python on this interpreter.", "Bu Python sürümü dosyayı ayrıştıramadı."),
    "manifest": ("Could not parse package.json.", "package.json ayrıştırılamadı."),
    "bad_config": (
        "Invalid or unreadable guardian policy.",
        "Guardian ayar dosyası geçersiz veya okunamıyor.",
    ),
    "bad_threshold": ("Use low, medium, high or never.", "low, medium, high veya never seç."),
    "bad_list": (
        "Expected a list of nonempty strings.",
        "Boş olmayan metinlerden oluşan bir liste gerekli.",
    ),
    "bad_rule": (
        "Unknown rule in disable. Run the rules command.",
        "Bilinmeyen kural. rules komutuyla listeyi kontrol et.",
    ),
    "bad_limit": (
        "max_kib must be 1–4096 and max_files 1–100000.",
        "max_kib 1–4096 ve max_files 1–100000 arasında olmalı.",
    ),
    "bad_root": (
        "Choose a readable directory that is not a link.",
        "Bağlantı olmayan, okunabilir bir klasör seç.",
    ),
    "write": (
        "Could not create the output file. Use a new path in an existing directory.",
        "Rapor yazılamadı. Var olan bir klasörde yeni bir dosya adı kullan.",
    ),
    "exists": (
        "Output already exists. Choose a new filename.",
        "Çıktı dosyası zaten var. Yeni bir ad seç.",
    ),
    "invalid_args": ("Invalid arguments. See --help.", "Geçersiz komut. --help ile seçenekleri gör."),
    "limited": (
        "More results are available in JSON or SARIF.",
        "Kalan sonuçları JSON veya SARIF biçiminde görebilirsin.",
    ),
}


def t(lang: Language, key: str) -> str:
    return MESSAGES[key][lang == "tr"]


def verdict(report: Report, lang: Language) -> str:
    status = report.status()
    if not status and report.threshold == "never":
        return t(lang, "done")
    return t(lang, ("pass", "fail", "partial")[status])
