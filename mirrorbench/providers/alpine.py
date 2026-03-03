"""
Alpine Linux mirror provider.

Fetches from the official mirror list:
  https://mirrors.alpinelinux.org/mirrors.json

Alpine uses APK packages. Test path is the APKINDEX for the main repo.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Alpine Linux"
RELEASES = ["edge", "3.21", "3.20", "3.19", "3.18", "3.17"]
DEFAULT_RELEASE = "3.21"
RELEASE_LABELS = {
    "edge": "Edge (Rolling)",
    "3.21": "3.21 (Stable) ★",
    "3.20": "3.20",
    "3.19": "3.19",
    "3.18": "3.18 (LTS)",
    "3.17": "3.17",
}
# Informational only; get_test_path() is used by the runner
TEST_PATH = "v{release}/main/x86_64/APKINDEX.tar.gz"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    if release == "edge":
        return "edge/main/x86_64/APKINDEX.tar.gz"
    return f"v{release}/main/x86_64/APKINDEX.tar.gz"


_MIRRORS_JSON_URL = "https://mirrors.alpinelinux.org/mirrors.json"

_FALLBACK_MIRRORS: list[dict] = [
    # CDN / Official
    {"url": "https://dlcdn.alpinelinux.org/alpine/",              "country": "Global",         "cc": ""},
    # Europe
    {"url": "https://mirror.leaseweb.net/alpine/linux/",          "country": "Netherlands",    "cc": "nl"},
    {"url": "https://ftp.nluug.nl/os/Linux/distr/alpine/",        "country": "Netherlands",    "cc": "nl"},
    {"url": "https://mirror.init7.net/alpine/",                    "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.fau.de/alpine/",                         "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/alpine/",         "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.acc.umu.se/mirror/alpinelinux.org/",     "country": "Sweden",         "cc": "se"},
    {"url": "https://mirrors.dotsrc.org/alpine/",                 "country": "Denmark",        "cc": "dk"},
    {"url": "https://mirrors.ircam.fr/pub/alpine/",               "country": "France",         "cc": "fr"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/alpine/alpine/",    "country": "Poland",         "cc": "pl"},
    {"url": "https://mirror.yandex.ru/mirrors/alpine/",           "country": "Russia",         "cc": "ru"},
    {"url": "https://ftp.belnet.be/mirror/alpine/",               "country": "Belgium",        "cc": "be"},
    {"url": "https://alpine.mirror.garr.it/mirrors/alpine/",      "country": "Italy",          "cc": "it"},
    {"url": "https://mirror.karneval.cz/pub/linux/alpine/",       "country": "Czech Republic", "cc": "cz"},
    {"url": "https://ftp.fsn.hu/pub/linux/alpine/",               "country": "Hungary",        "cc": "hu"},
    {"url": "https://mirrors.m247.ro/alpine/",                    "country": "Romania",        "cc": "ro"},
    {"url": "https://mirror.mirohost.net/alpine/",                "country": "Ukraine",        "cc": "ua"},
    {"url": "https://mirror.terrahost.no/alpine/",                "country": "Norway",         "cc": "no"},
    {"url": "https://mirrors.nfsi.pt/alpine/",                    "country": "Portugal",       "cc": "pt"},
    {"url": "https://mirror.easyname.at/alpine/",                 "country": "Austria",        "cc": "at"},
    {"url": "https://mirrors.nic.sk/alpine/",                     "country": "Slovakia",       "cc": "sk"},
    {"url": "https://mirrors.ludost.net/alpine/",                 "country": "Bulgaria",       "cc": "bg"},
    # Turkey
    {"url": "https://mirror.alastyr.com/alpine/alpine/",          "country": "Turkey",         "cc": "tr"},
    {"url": "https://mirror.rackdc.com/alpine/",                  "country": "Turkey",         "cc": "tr"},
    # Asia-Pacific
    {"url": "https://mirrors.aliyun.com/alpine/",                 "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/alpine/",       "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/alpine/",                "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.bfsu.edu.cn/alpine/",                "country": "China",          "cc": "cn"},
    {"url": "https://mirror.aarnet.edu.au/pub/alpine/",           "country": "Australia",      "cc": "au"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/alpine/",          "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.sg.gs/alpine/",                       "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirror.kakao.com/alpine/",                   "country": "South Korea",    "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/alpine/",                    "country": "South Korea",    "cc": "kr"},
    {"url": "https://mirror.cse.iitk.ac.in/alpine/",             "country": "India",          "cc": "in"},
    {"url": "https://mirror.kku.ac.th/alpine/",                   "country": "Thailand",       "cc": "th"},
    {"url": "https://mirror.fsmg.org.nz/alpine/",                 "country": "New Zealand",    "cc": "nz"},
    {"url": "https://mirror.poliwangi.ac.id/alpine/",             "country": "Indonesia",      "cc": "id"},
    {"url": "https://mirror.bizflycloud.vn/alpine/",              "country": "Vietnam",        "cc": "vn"},
    {"url": "https://mirror.ubuntu.org.my/alpine/",               "country": "Malaysia",       "cc": "my"},
    # Americas
    {"url": "https://mirrors.kernel.org/alpine/",                 "country": "United States",  "cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/alpine/",      "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/alpine/",                  "country": "Canada",         "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/alpine/",         "country": "Canada",         "cc": "ca"},
    {"url": "https://alpine.c3sl.ufpr.br/",                       "country": "Brazil",         "cc": "br"},
    {"url": "https://mirror.akira.network/alpine/",               "country": "Mexico",         "cc": "mx"},
    # Africa / Middle East
    {"url": "https://alpine.mirror.ac.za/",                       "country": "South Africa",   "cc": "za"},
    {"url": "https://mirror.isoc.org.il/pub/alpine/",             "country": "Israel",         "cc": "il"},
]


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRRORS_JSON_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                url = item.get("url", "").strip()
                if not url or not url.startswith("http"):
                    continue
                country = item.get("country", "--")
                cc = item.get("country_code", "") or ""
                mirrors.append({"url": url.rstrip("/") + "/", "country": country, "cc": cc})
    except Exception:
        pass

    if not mirrors:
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
            distro="alpine",
            release=release,
        ))
    return entries
