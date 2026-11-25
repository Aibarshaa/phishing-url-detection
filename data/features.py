"""
features.py — превращает URL в вектор числовых признаков.

Используется:
  * Data engineer — для построения data/features.csv;
  * ML engineer   — в демо (ссылка -> признаки -> модель);
  * XAI analyst   — для adversarial-тестов (меняем URL, смотрим, как меняются признаки).

Пример:
    from features import get_features, FEATURE_NAMES
    get_features("http://secure-login.paypa1.com/verify?id=1")
    # -> {'url_length': 43, 'domain_length': 22, ...}

Зависимости: только стандартная библиотека Python.
"""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

SUSPICIOUS_WORDS = ("login", "verify", "secure", "account", "update", "bank")

# Порядок столбцов в features.csv (label идёт после них последним).
FEATURE_NAMES = [
    "url_length",        # длина всего URL в символах
    "domain_length",     # длина домена (хоста) без порта
    "num_dots",          # число точек во всём URL
    "num_hyphens",       # число дефисов во всём URL
    "has_at",            # 1, если в URL есть «@»
    "has_https",         # 1, если схема https
    "has_ip",            # 1, если вместо домена IP-адрес
    "num_digits",        # число цифр во всём URL
    "num_slashes",       # число «/» во всём URL
    "has_suspicious_word",   # 1, если есть хотя бы одно подозрительное слово
    "num_suspicious_words",  # сколько разных подозрительных слов встретилось
]

# Рекомендуемый набор после отбора признаков (notebooks/02_feature_selection_baseline.ipynb):
# num_suspicious_words убран — дублирует has_suspicious_word (r = 0.93) и не добавляет качества.
SELECTED_FEATURES = [f for f in FEATURE_NAMES if f != "num_suspicious_words"]


def _get_host(url: str) -> str:
    """Достаёт хост из URL. Если схемы нет (example.com/path) — добавляет её для разбора."""
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    try:
        host = urlsplit(url).hostname or ""
    except ValueError:  # битый URL, например неправильный IPv6 в []
        host = ""
    return host.lower()


def _is_ip(host: str) -> int:
    """1, если хост — IPv4/IPv6 (в т.ч. в hex-записи вида 0x7f.0x0.0x0.0x1)."""
    if not host:
        return 0
    try:
        ipaddress.ip_address(host)
        return 1
    except ValueError:
        pass
    # IPv4, записанный в 16-ричном виде, — частый приём фишеров
    if re.fullmatch(r"(0x[0-9a-f]+\.){3}0x[0-9a-f]+", host):
        return 1
    return 0


def get_features(url: str) -> dict:
    """Возвращает словарь {имя_признака: число} для одной ссылки."""
    url = "" if url is None else str(url).strip()
    lower = url.lower()
    host = _get_host(url)
    found_words = [w for w in SUSPICIOUS_WORDS if w in lower]

    return {
        "url_length": len(url),
        "domain_length": len(host),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "has_at": int("@" in url),
        "has_https": int(lower.startswith("https://")),
        "has_ip": _is_ip(host),
        "num_digits": sum(ch.isdigit() for ch in url),
        "num_slashes": url.count("/"),
        "has_suspicious_word": int(bool(found_words)),
        "num_suspicious_words": len(found_words),
    }


def get_features_list(url: str, names: list | None = None) -> list:
    """То же самое, но списком — удобно для model.predict([...]).
    По умолчанию порядок FEATURE_NAMES; для модели на отобранных признаках передайте names=SELECTED_FEATURES."""
    f = get_features(url)
    return [f[name] for name in (names or FEATURE_NAMES)]


if __name__ == "__main__":
    for u in [
        "https://www.google.com/",
        "http://192.168.0.1/paypal/login.php",
        "http://secure-account-update.bank-verify.com.ru/signin@user",
    ]:
        print(u, "->", get_features(u))
