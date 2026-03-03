"""
Pardus mirror provider.

Pardus is a Debian-based Turkish national Linux distribution,
developed by TÜBİTAK ULAKBİM.

Official mirror: https://depo.pardus.org.tr/pardus/
Mirror list: various Turkish academic & ISP mirrors.
"""
from __future__ import annotations

from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Pardus"
RELEASES = [
    "yirmiuc",    # 23
    "yirmiuc-1",  # 23.1
    "yirmiuc-2",  # 23.2
    "yirmiiki",   # 21 (LTS)
]
DEFAULT_RELEASE = "yirmiuc"
RELEASE_LABELS = {
    "yirmiuc":    "23 Yirmüç (Güncel) ★",
    "yirmiuc-1":  "23.1",
    "yirmiuc-2":  "23.2",
    "yirmiiki":   "21 Yirmiiki (LTS)",
}
TEST_PATH = "dists/{release}/Release"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return f"dists/{release}/Release"


_FALLBACK_MIRRORS: list[dict] = [
    # Official TÜBİTAK
    {"url": "https://depo.pardus.org.tr/pardus/",           "country": "Turkey", "cc": "tr"},
    # Academic mirrors
    {"url": "https://pardus.muğla.edu.tr/pardus/",          "country": "Turkey", "cc": "tr"},
    {"url": "https://pardus.ankara.edu.tr/pardus/",         "country": "Turkey", "cc": "tr"},
    {"url": "https://ftp.linux.org.tr/pardus/",             "country": "Turkey", "cc": "tr"},
    {"url": "https://mirror.alastyr.com/pardus/pardus/",    "country": "Turkey", "cc": "tr"},
    {"url": "https://mirror.rackdc.com/pardus/",            "country": "Turkey", "cc": "tr"},
    {"url": "https://mirror.netinternet.com.tr/pardus/",    "country": "Turkey", "cc": "tr"},
    {"url": "https://mirror.isnet.net.tr/pardus/pardus/",   "country": "Turkey", "cc": "tr"},
    {"url": "https://mirror.duocast.net/pardus/",           "country": "Turkey", "cc": "tr"},
    # International fallback
    {"url": "https://ftp.fau.de/pardus/",                    "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.init7.net/pardus/",              "country": "Switzerland", "cc": "ch"},
    {"url": "https://mirrors.dotsrc.org/pardus/",            "country": "Denmark",     "cc": "dk"},
]


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors = list(_FALLBACK_MIRRORS)
    entries = []
    seen: set[str] = set()
    for m in mirrors:
        url = m["url"].rstrip("/") + "/"
        if url in seen or not url.startswith("http"):
            continue
        seen.add(url)
        entries.append(MirrorEntry(
            url=url,
            country=m.get("country", "--"),
            country_code=m.get("cc", ""),
            distro="pardus",
            release=release,
        ))
    return entries
