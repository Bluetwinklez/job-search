"""Metin içinde anahtar kelime/yetenek eşleşmesi için ortak yardımcılar."""

from __future__ import annotations

import re

STOPWORDS = {
    "ve", "ile", "bir", "bu", "de", "da", "için", "olan", "gibi", "çok",
    "the", "and", "for", "with", "our", "you", "are", "your",
}


def fold(text: str) -> str:
    """Büyük/küçük harf ve i/ı farkını kaldırır.

    `"İ".lower()` iki karakter (i + birleşen nokta), `"I".lower()` ise "i" döner;
    bu yüzden "İletişim" ile "iletişim", "BAKIM" ile "bakım" düz `lower()` ile eşleşmez.
    """
    return text.replace("İ", "i").lower().replace("ı", "i")


def contains_keyword(text: str, keyword: str) -> bool:
    """`keyword`nun `text` içinde tam kelime/öbek olarak geçip geçmediğini döner."""
    return re.search(rf"(?<!\w){re.escape(fold(keyword))}(?!\w)", fold(text)) is not None


def split_keywords(phrase: str) -> set[str]:
    """Çok kelimeli bir ifadeyi (ör. 'Reçete karşılama') anlamlı tekil kelimelere ayırır.

    Bu, ifadenin tamamı bir metinde birebir geçmese bile ("reçete karşılama
    süreci" gibi bir varyasyon geçtiğinde) kısmi eşleşme sağlamak için kullanılır.
    """
    words = {fold(w.strip(".,;:()/\\-")) for w in phrase.split()}
    return {w for w in words if len(w) >= 4 and w not in STOPWORDS}
