"""
Fedora mirror provider.

Fetches from the Fedora MirrorManager metalink/mirrorlist:
  https://mirrors.fedoraproject.org/mirrorlist?repo=fedora-{release}&arch=x86_64&country=global

Falls back to a well-known static list.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Fedora"
RELEASES = ["43", "42", "41", "40", "39"]
DEFAULT_RELEASE = "43"
RELEASE_LABELS = {
    "43": "Fedora 43 (Latest) ★",
    "42": "Fedora 42",
    "41": "Fedora 41",
    "40": "Fedora 40",
    "39": "Fedora 39",
}
TEST_PATH = "Everything/x86_64/os/repodata/repomd.xml"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    """Full path relative to mirror base URL for speed-testing a Fedora mirror."""
    return f"releases/{release}/Everything/x86_64/os/repodata/repomd.xml"


_MIRRORLIST_URL = (
    "https://mirrors.fedoraproject.org/mirrorlist"
    "?repo=fedora-{release}&arch=x86_64&country=global"
)

# NOTE: These are BASE URLs. get_test_path(release) appends the release-specific path.
_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirror.math.princeton.edu/pub/fedora/linux/",   "country": "United States", "cc": "us"},
    {"url": "https://mirrors.kernel.org/fedora/",                     "country": "United States", "cc": "us"},
    {"url": "https://mirror.rackspace.com/fedora/",                  "country": "United States", "cc": "us"},
    {"url": "https://mirror.siena.edu/fedora/linux/",                "country": "United States", "cc": "us"},
    {"url": "https://fedora.mirror.lrz.de/linux/",                   "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.fau.de/fedora/linux/",                      "country": "Germany",       "cc": "de"},
    {"url": "https://mirror.netcologne.de/fedora/linux/",            "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/fedora/linux/",      "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.gwdg.de/pub/linux/fedora/linux/",           "country": "Germany",       "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/fedora/linux/",              "country": "Denmark",       "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/fedora/linux/",           "country": "Sweden",        "cc": "se"},
    {"url": "https://ftp.nsc.liu.se/pub/fedora/linux/",              "country": "Sweden",        "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/fedora/",       "country": "Netherlands",   "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/fedora.redhat.com/fedora/linux/", "country": "Belgium", "cc": "be"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/Fedora/",             "country": "Japan",         "cc": "jp"},
    {"url": "https://mirrors.aliyun.com/fedora/",                    "country": "China",         "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/fedora/",          "country": "China",         "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/fedora/",                   "country": "China",         "cc": "cn"},
    {"url": "https://mirror.aarnet.edu.au/pub/fedora/linux/",        "country": "Australia",     "cc": "au"},
    {"url": "https://mirror.init7.net/fedora/linux/",                "country": "Switzerland",   "cc": "ch"},
    {"url": "https://mirrors.ircam.fr/pub/fedora/linux/",            "country": "France",        "cc": "fr"},
    {"url": "https://mirror.its.dal.ca/fedora/linux/",               "country": "Canada",        "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/fedora/linux/",      "country": "Canada",        "cc": "ca"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/fedora/linux/",        "country": "Poland",        "cc": "pl"},
    {"url": "https://mirror.karneval.cz/pub/linux/fedora/linux/",    "country": "Czech Republic","cc": "cz"},
    {"url": "https://fedora.mirror.garr.it/mirrors/fedora/linux/",  "country": "Italy",         "cc": "it"},
    {"url": "https://ftp.riken.jp/Linux/fedora/linux/",              "country": "Japan",         "cc": "jp"},
    {"url": "https://mirror.sg.gs/fedora/linux/",                    "country": "Singapore",     "cc": "sg"},
    {"url": "https://mirrors.nipa.cloud/fedora/linux/",              "country": "South Korea",   "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/fedora/linux/",                 "country": "South Korea",   "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/fedora/linux/",              "country": "Turkey",        "cc": "tr"},
    {"url": "https://mirror.rackdc.com/fedora/linux/",               "country": "Turkey",        "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/fedora/linux/",  "country": "Finland",       "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/fedora/linux/",             "country": "Norway",        "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/fedora/linux/",         "country": "Greece",        "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/fedora/linux/",                 "country": "Romania",       "cc": "ro"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/fedora/linux/",             "country": "Ukraine",       "cc": "ua"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/fedora/linux/",            "country": "Hungary",       "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/fedora/linux/",                "country": "Russia",        "cc": "ru"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/fedora/",                 "country": "India",         "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/fedora/linux/",          "country": "Indonesia",     "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/fedora/linux/",              "country": "New Zealand",   "cc": "nz"},
    # Brazil
    {"url": "https://fedora.c3sl.ufpr.br/linux/",                    "country": "Brazil",        "cc": "br"},
    # Mexico
    {"url": "https://mirror.akira.network/fedora/linux/",            "country": "Mexico",        "cc": "mx"},
    # South Africa
    {"url": "https://fedora.mirror.ac.za/",                          "country": "South Africa",  "cc": "za"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/fedora/",                 "country": "Vietnam",       "cc": "vn"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/fedora/linux/",                 "country": "Portugal",      "cc": "pt"},
    # Spain
    {"url": "https://ftp.cica.es/fedora/linux/",                     "country": "Spain",         "cc": "es"},
    # Austria
    {"url": "https://mirror.easyname.at/fedora/linux/",              "country": "Austria",       "cc": "at"},
]


def _infer_cc(url: str) -> str:
    m = re.search(r"\.([a-z]{2})(?:/|$)", url.lower())
    if m:
        tld = m.group(1)
        if tld not in ("com", "net", "org", "edu", "gov", "io", "de", "jp", "fr", "uk", "cn", "au", "br"):
            return tld
    return ""


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        url = _MIRRORLIST_URL.format(release=release)
        req = urllib.request.Request(url, headers={"User-Agent": "MirrorBench/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        for line in body.splitlines():
            line = line.strip()
            if line.startswith("#") or not line:
                continue
            if line.startswith("http"):
                # strip the /Everything/... path to get base
                base = re.sub(r"/releases/.*", "/", line)
                # but keep full path for testing
                cc = _infer_cc(line)
                mirrors.append({"url": base, "country": "--", "cc": cc})
    except Exception:
        pass

    if not mirrors:
        mirrors = [{
            "url": m["url"].format(release=release),
            "country": m["country"],
            "cc": m["cc"]
        } for m in _FALLBACK_MIRRORS]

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
            distro="fedora",
            release=release,
        ))
    return entries
