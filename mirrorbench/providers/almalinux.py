"""
AlmaLinux mirror provider.

Fetches from the AlmaLinux MirrorManager API:
  https://mirrors.almalinux.org/mirrorlist/{major}/baseos

Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import re
import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "AlmaLinux"
RELEASES = ["9.6", "9.5", "9.4", "9.3", "8.10", "8.9"]
DEFAULT_RELEASE = "9.6"
RELEASE_LABELS = {
    "9.6":  "9.6 (Latest) ★",
    "9.5":  "9.5",
    "9.4":  "9.4",
    "9.3":  "9.3",
    "8.10": "8.10 (EOL Mar 2029)",
    "8.9":  "8.9",
}
# Informational only – get_test_path() is used by the runner
TEST_PATH = "{release}/BaseOS/x86_64/os/repodata/repomd.xml"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    """Path relative to mirror base URL for speed/availability testing."""
    return f"{release}/BaseOS/x86_64/os/repodata/repomd.xml"


_MIRRORLIST_URL = "https://mirrors.almalinux.org/mirrorlist/{major}/baseos"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://repo.almalinux.org/almalinux/",              "country": "Global",        "cc": ""},
    {"url": "https://mirrors.kernel.org/almalinux/",              "country": "United States",  "cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/almalinux/",   "country": "United States",  "cc": "us"},
    {"url": "https://mirror.siena.edu/almalinux/",                "country": "United States",  "cc": "us"},
    {"url": "https://mirror.rackspace.com/almalinux/",            "country": "United States",  "cc": "us"},
    {"url": "https://almalinux.mirror.constant.com/",             "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/almalinux/",               "country": "Canada",         "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/almalinux/",      "country": "Canada",         "cc": "ca"},
    {"url": "https://almalinux.mirror.lrz.de/",                   "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.fau.de/almalinux/",                      "country": "Germany",        "cc": "de"},
    {"url": "https://mirror.netcologne.de/almalinux/",            "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/almalinux/",      "country": "Germany",        "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/almalinux/",              "country": "Denmark",        "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/almalinux/",           "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/almalinux/","country": "Netherlands",    "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/almalinux/",            "country": "Belgium",        "cc": "be"},
    {"url": "https://mirrors.ircam.fr/pub/almalinux/",            "country": "France",         "cc": "fr"},
    {"url": "https://almalinux.mirror.garr.it/mirrors/almalinux/","country": "Italy",         "cc": "it"},
    {"url": "https://mirror.init7.net/almalinux/",                "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/almalinux/",        "country": "Poland",         "cc": "pl"},
    {"url": "https://ftp.nsc.liu.se/pub/almalinux/",              "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/AlmaLinux/",       "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/almalinux/",        "country": "Australia",      "cc": "au"},
    {"url": "https://mirrors.aliyun.com/almalinux/",              "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/almalinux/",    "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/almalinux/",             "country": "China",          "cc": "cn"},
    {"url": "https://mirror.sg.gs/almalinux/",                    "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirror.kakao.com/almalinux/",                "country": "South Korea",    "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/almalinux/",                 "country": "South Korea",    "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/almalinux/almalinux/",    "country": "Turkey",         "cc": "tr"},
    {"url": "https://mirror.rackdc.com/almalinux/",               "country": "Turkey",         "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/almalinux/",  "country": "Finland",        "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/almalinux/",             "country": "Norway",         "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/almalinux/",         "country": "Greece",         "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/almalinux/",                 "country": "Romania",        "cc": "ro"},
    # Czech Republic
    {"url": "https://mirror.karneval.cz/pub/linux/almalinux/",    "country": "Czech Republic", "cc": "cz"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/almalinux/",            "country": "Hungary",        "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/almalinux/",                "country": "Russia",         "cc": "ru"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/almalinux/",             "country": "Ukraine",        "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/almalinux/",          "country": "India",          "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/almalinux/",          "country": "Indonesia",      "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/almalinux/",              "country": "New Zealand",    "cc": "nz"},
    # Brazil
    {"url": "https://almalinux.c3sl.ufpr.br/",                    "country": "Brazil",         "cc": "br"},
    # South Africa
    {"url": "https://almalinux.mirror.ac.za/",                    "country": "South Africa",   "cc": "za"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/almalinux/",           "country": "Vietnam",        "cc": "vn"},
    # Mexico
    {"url": "https://mirror.akira.network/almalinux/",            "country": "Mexico",         "cc": "mx"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/almalinux/",                 "country": "Portugal",       "cc": "pt"},
    # Spain
    {"url": "https://ftp.cica.es/almalinux/",                     "country": "Spain",          "cc": "es"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/almalinux/",            "country": "Malaysia",       "cc": "my"},
]


def _infer_cc(url: str) -> str:
    m = re.search(r"\.([a-z]{2})(?:/|$)", url.lower())
    if m:
        tld = m.group(1)
        if tld not in ("com", "net", "org", "edu", "gov", "io"):
            return tld
    return ""


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    major = release.split(".")[0]
    mirrors: list[dict] = []
    try:
        url = _MIRRORLIST_URL.format(major=major)
        req = urllib.request.Request(url, headers={"User-Agent": "MirrorBench/1.0",
                                                    "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        # Response may be a list of dicts with "url" field, or plain list of URLs
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    raw = item.get("url", "")
                elif isinstance(item, str):
                    raw = item
                else:
                    continue
                if raw.startswith("http"):
                    base = re.sub(r"/" + re.escape(release) + r"/.*", "/", raw)
                    base = re.sub(r"/\d+\.\d+/.*", "/", base)
                    cc = _infer_cc(raw)
                    mirrors.append({"url": base, "country": "--", "cc": cc})
    except Exception:
        pass

    if not mirrors:
        mirrors = list(_FALLBACK_MIRRORS)

    entries = []
    seen: set[str] = set()
    for m in mirrors:
        url_val = m["url"].rstrip("/") + "/"
        if url_val in seen or not url_val.startswith("http"):
            continue
        seen.add(url_val)
        entries.append(MirrorEntry(
            url=url_val,
            country=m.get("country", "--"),
            country_code=m.get("cc", ""),
            distro="almalinux",
            release=release,
        ))
    return entries
