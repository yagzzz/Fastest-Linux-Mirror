"""
CentOS Stream mirror provider.

CentOS Stream is the upstream development platform for RHEL.
Official content delivery: https://mirror.stream.centos.org/

Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "CentOS Stream"
RELEASES = ["10", "9"]
DEFAULT_RELEASE = "10"
RELEASE_LABELS = {
    "10": "Stream 10 (Current) ★",
    "9":  "Stream 9",
}
# Informational only; get_test_path() is used by the runner
TEST_PATH = "{release}-stream/BaseOS/x86_64/os/repodata/repomd.xml"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return f"{release}-stream/BaseOS/x86_64/os/repodata/repomd.xml"


_METALINK_URL = (
    "https://mirrors.centos.org/metalink?repo=centos-stream-{release}&arch=x86_64"
)

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirror.stream.centos.org/",                  "country": "Global",         "cc": ""},
    {"url": "https://mirrors.kernel.org/centos-stream/",          "country": "United States",  "cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/centos/",      "country": "United States",  "cc": "us"},
    {"url": "https://mirror.rackspace.com/centos-stream/",        "country": "United States",  "cc": "us"},
    {"url": "https://mirror.siena.edu/centos-stream/",            "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/centos-stream/",           "country": "Canada",         "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/centos-stream/",  "country": "Canada",         "cc": "ca"},
    {"url": "https://centos-stream.mirror.lrz.de/",               "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.fau.de/centos-stream/",                  "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/centos-stream/",  "country": "Germany",        "cc": "de"},
    {"url": "https://mirror.netcologne.de/centos-stream/",        "country": "Germany",        "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/centos-stream/",          "country": "Denmark",        "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/centos-stream/",       "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nsc.liu.se/pub/centos-stream/",          "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/centos-stream/","country": "Netherlands", "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/centos-stream/",        "country": "Belgium",        "cc": "be"},
    {"url": "https://mirrors.ircam.fr/pub/centos-stream/",        "country": "France",         "cc": "fr"},
    {"url": "https://centos-stream.mirror.garr.it/",              "country": "Italy",          "cc": "it"},
    {"url": "https://mirror.init7.net/centos-stream/",            "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/centos-stream/",    "country": "Poland",         "cc": "pl"},
    {"url": "https://mirror.karneval.cz/pub/linux/centos-stream/","country": "Czech Republic", "cc": "cz"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/CentOS-stream/",   "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/centos-stream/",    "country": "Australia",      "cc": "au"},
    {"url": "https://mirrors.aliyun.com/centos-stream/",          "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/centos-stream/","country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/centos-stream/",         "country": "China",          "cc": "cn"},
    {"url": "https://mirror.sg.gs/centos-stream/",                "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirror.kakao.com/centos-stream/",            "country": "South Korea",    "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/centos-stream/",             "country": "South Korea",    "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/centos-stream/",          "country": "Turkey",         "cc": "tr"},
    {"url": "https://mirror.rackdc.com/centos-stream/",           "country": "Turkey",         "cc": "tr"},
    # Russia
    {"url": "https://mirror.yandex.ru/centos-stream/",            "country": "Russia",         "cc": "ru"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/centos-stream/","country": "Finland",      "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/centos-stream/",         "country": "Norway",         "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/centos-stream/",     "country": "Greece",         "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/centos-stream/",             "country": "Romania",        "cc": "ro"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/centos-stream/",        "country": "Hungary",        "cc": "hu"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/centos-stream/",         "country": "Ukraine",        "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/centos-stream/",      "country": "India",          "cc": "in"},
    # Brazil
    {"url": "https://centos-stream.c3sl.ufpr.br/",                "country": "Brazil",         "cc": "br"},
    # South Africa
    {"url": "https://centos-stream.mirror.ac.za/",                "country": "South Africa",   "cc": "za"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/centos-stream/",          "country": "New Zealand",    "cc": "nz"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/centos-stream/",       "country": "Vietnam",        "cc": "vn"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/centos-stream/",             "country": "Portugal",       "cc": "pt"},
    # Mexico
    {"url": "https://mirror.akira.network/centos-stream/",        "country": "Mexico",         "cc": "mx"},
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
    try:
        url = _METALINK_URL.format(release=release)
        req = urllib.request.Request(url, headers={"User-Agent": "MirrorBench/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        extra: list[dict] = []
        for line in body.splitlines():
            line = line.strip()
            match = re.search(r'<url[^>]*>(https?://[^<]+)</url>', line)
            raw = match.group(1).strip() if match else (line if line.startswith("http") else "")
            if not raw:
                continue
            base = re.sub(r"/" + re.escape(release) + r"-stream/.*", "/", raw)
            extra.append({"url": base, "country": "--", "cc": _infer_cc(raw)})
        if extra:
            mirrors = extra + mirrors
    except Exception:
        pass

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
            distro="centos",
            release=release,
        ))
    return entries
