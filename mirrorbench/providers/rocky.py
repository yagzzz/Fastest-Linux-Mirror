"""
Rocky Linux mirror provider.

Fetches from the Rocky Linux MirrorManager API:
  https://mirrors.rockylinux.org/mirrorlist?arch=x86_64&repo=BaseOS-{major}

Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Rocky Linux"
RELEASES = ["9.6", "9.5", "9.4", "9.3", "8.10", "8.9"]
DEFAULT_RELEASE = "9.6"
RELEASE_LABELS = {
    "9.6":  "9.6 (Latest) ★",
    "9.5":  "9.5",
    "9.4":  "9.4",
    "9.3":  "9.3",
    "8.10": "8.10 (EOL Dec 2029)",
    "8.9":  "8.9",
}
# Informational only – get_test_path() is used by the runner
TEST_PATH = "{release}/BaseOS/x86_64/os/repodata/repomd.xml"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    """Path relative to mirror base URL for speed/availability testing."""
    return f"{release}/BaseOS/x86_64/os/repodata/repomd.xml"


_MIRRORLIST_URL = (
    "https://mirrors.rockylinux.org/mirrorlist"
    "?arch=x86_64&repo=BaseOS-{major}"
)

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://dl.rockylinux.org/pub/rocky/",               "country": "Global",        "cc": ""},
    {"url": "https://mirrors.kernel.org/rocky/",                  "country": "United States",  "cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/rocky/",       "country": "United States",  "cc": "us"},
    {"url": "https://mirror.siena.edu/rocky/",                    "country": "United States",  "cc": "us"},
    {"url": "https://rocky.mirror.constant.com/",                 "country": "United States",  "cc": "us"},
    {"url": "https://mirror.rackspace.com/rocky-linux/",          "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/rocky/",                   "country": "Canada",         "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/rocky/",          "country": "Canada",         "cc": "ca"},
    {"url": "https://rocky.mirror.lrz.de/",                       "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.fau.de/rocky-linux/",                    "country": "Germany",        "cc": "de"},
    {"url": "https://mirror.netcologne.de/rocky-linux/",          "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/rocky/",          "country": "Germany",        "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/rocky/",                  "country": "Denmark",        "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/rocky/",               "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/rocky/",    "country": "Netherlands",    "cc": "nl"},
    {"url": "https://mirror.i3d.net/pub/rocky/",                  "country": "Netherlands",    "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/rocky/",                "country": "Belgium",        "cc": "be"},
    {"url": "https://mirrors.ircam.fr/pub/rocky/",                "country": "France",         "cc": "fr"},
    {"url": "https://rocky.mirror.garr.it/mirrors/rocky/",       "country": "Italy",          "cc": "it"},
    {"url": "https://mirror.init7.net/rocky/",                    "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/rocky/",            "country": "Poland",         "cc": "pl"},
    {"url": "https://ftp.nsc.liu.se/pub/rocky/",                  "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/Rocky/",           "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/rocky/",            "country": "Australia",      "cc": "au"},
    {"url": "https://mirrors.aliyun.com/rockylinux/",             "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/rocky/",        "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/rocky/",                 "country": "China",          "cc": "cn"},
    {"url": "https://mirror.sg.gs/rocky/",                        "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirrors.nipa.cloud/rocky/",                  "country": "South Korea",    "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/rocky-linux/",               "country": "South Korea",    "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/rocky/rocky/",            "country": "Turkey",         "cc": "tr"},
    {"url": "https://mirror.rackdc.com/rocky/",                   "country": "Turkey",         "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/rocky/",      "country": "Finland",        "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/rocky/",                 "country": "Norway",         "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/rocky/",             "country": "Greece",         "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/rocky/",                     "country": "Romania",        "cc": "ro"},
    # Czech Republic
    {"url": "https://mirror.karneval.cz/pub/linux/rocky/",        "country": "Czech Republic", "cc": "cz"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/rocky/",                "country": "Hungary",        "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/rocky/",                    "country": "Russia",         "cc": "ru"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/rocky/",                 "country": "Ukraine",        "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/rocky/",              "country": "India",          "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/rocky/",              "country": "Indonesia",      "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/rocky/",                  "country": "New Zealand",    "cc": "nz"},
    # Brazil
    {"url": "https://rocky.c3sl.ufpr.br/",                        "country": "Brazil",         "cc": "br"},
    # South Africa
    {"url": "https://rocky.mirror.ac.za/",                        "country": "South Africa",   "cc": "za"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/rocky/",               "country": "Vietnam",        "cc": "vn"},
    # Mexico
    {"url": "https://mirror.akira.network/rocky/",                "country": "Mexico",         "cc": "mx"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/rocky/",                     "country": "Portugal",       "cc": "pt"},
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
        req = urllib.request.Request(url, headers={"User-Agent": "MirrorBench/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("#") or not line:
                continue
            if line.startswith("http"):
                # Strip release-specific path to get base URL
                base = re.sub(r"/" + re.escape(release) + r"/.*", "/", line)
                base = re.sub(r"/\d+\.\d+/.*", "/", base)
                cc = _infer_cc(line)
                mirrors.append({"url": base, "country": "--", "cc": cc})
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
            distro="rocky",
            release=release,
        ))
    return entries
