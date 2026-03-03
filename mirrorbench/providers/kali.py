"""
Kali Linux mirror provider.

Kali uses a rolling-release model.  The official mirror list is published at:
  https://http.kali.org/README  (plain text with mirror info)

Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Kali Linux"
# Kali is rolling – "kali-rolling" is the only real release
RELEASES = ["kali-rolling", "kali-last-snapshot"]
DEFAULT_RELEASE = "kali-rolling"
RELEASE_LABELS = {
    "kali-rolling":       "Rolling (Latest) ★",
    "kali-last-snapshot": "Last Snapshot (Stable)",
}
TEST_PATH = "dists/{release}/Release"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return f"dists/{release}/Release"


_README_URL = "https://http.kali.org/README"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://http.kali.org/kali/",                                "country": "Global",        "cc": ""},
    {"url": "https://kali.download/kali/",                                "country": "Global",        "cc": ""},
    {"url": "https://mirror.math.princeton.edu/pub/kali/kali/",          "country": "United States",  "cc": "us"},
    {"url": "https://mirrors.kernel.org/kali/",                           "country": "United States",  "cc": "us"},
    {"url": "https://kali.mirror.constant.com/kali/",                    "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/kali/kali/",                       "country": "Canada",         "cc": "ca"},
    {"url": "https://ftp.halifax.rwth-aachen.de/kali/",                  "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.fau.de/kali/kali/",                              "country": "Germany",        "cc": "de"},
    {"url": "https://mirror.netcologne.de/kali/",                         "country": "Germany",        "cc": "de"},
    {"url": "https://kali.mirror.lrz.de/kali/",                          "country": "Germany",        "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/kali/kali/",                     "country": "Denmark",        "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/kali.org/kali/",              "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nluug.nl/os/Linux/distr/kali/",                 "country": "Netherlands",    "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/kali.org/",                    "country": "Belgium",        "cc": "be"},
    {"url": "https://mirrors.ircam.fr/pub/kali/",                         "country": "France",         "cc": "fr"},
    {"url": "https://kali.mirror.garr.it/mirrors/kali/",                 "country": "Italy",          "cc": "it"},
    {"url": "https://mirror.init7.net/kali/",                             "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/kali/",                    "country": "Poland",         "cc": "pl"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/kali/",                   "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/kali/",                    "country": "Australia",      "cc": "au"},
    {"url": "https://mirrors.aliyun.com/kali/",                          "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/kali/",                "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/kali/",                         "country": "China",          "cc": "cn"},
    {"url": "https://mirror.sg.gs/kali/",                                 "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirror.kakao.com/kali/",                             "country": "South Korea",    "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/kali/kali/",                     "country": "Turkey",         "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/kali/",              "country": "Finland",        "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/kali/kali/",                    "country": "Norway",         "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/kali/",                     "country": "Greece",         "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/kali/kali/",                        "country": "Romania",        "cc": "ro"},
    # Czech Republic
    {"url": "https://mirror.karneval.cz/pub/linux/kali/kali/",           "country": "Czech Republic", "cc": "cz"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/kali/",                        "country": "Hungary",        "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/kali/",                            "country": "Russia",         "cc": "ru"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/kali/",                         "country": "Ukraine",        "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/kali/",                       "country": "India",          "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/kali/",                      "country": "Indonesia",      "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/kali/",                          "country": "New Zealand",    "cc": "nz"},
    # Brazil
    {"url": "https://kali.c3sl.ufpr.br/kali/",                           "country": "Brazil",         "cc": "br"},
    # South Africa
    {"url": "https://kali.mirror.ac.za/kali/",                           "country": "South Africa",   "cc": "za"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/kali/",                       "country": "Vietnam",        "cc": "vn"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/kali/",                        "country": "Malaysia",       "cc": "my"},
    # Philippines
    {"url": "https://mirror.rise.ph/kali/",                               "country": "Philippines",    "cc": "ph"},
    # Mexico
    {"url": "https://mirror.akira.network/kali/",                        "country": "Mexico",         "cc": "mx"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/kali/",                             "country": "Portugal",       "cc": "pt"},
]


def _infer_cc(url: str) -> str:
    m = re.search(r"\.([a-z]{2})(?:/|$)", url.lower())
    if m:
        tld = m.group(1)
        if tld not in ("com", "net", "org", "edu", "gov", "io"):
            return tld
    return ""


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = list(_FALLBACK_MIRRORS)
    # Try to fetch live mirror list from README; it has lines like:
    # https://some.mirror.org/kali/
    try:
        req = urllib.request.Request(_README_URL, headers={"User-Agent": "MirrorBench/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        extra: list[dict] = []
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("http") and "kali" in line.lower():
                cc = _infer_cc(line)
                extra.append({"url": line.rstrip("/") + "/", "country": "--", "cc": cc})
        if extra:
            mirrors = extra + mirrors
    except Exception:
        pass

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
            distro="kali",
            release=release,
        ))
    return entries
