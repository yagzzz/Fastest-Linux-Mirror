"""
openSUSE mirror provider.

Fetches from the official openSUSE mirror list:
  https://mirrors.opensuse.org/ (HTML scrape or metalink)

Also uses MirrorBrain metalink JSON where available.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "openSUSE"
RELEASES = [
    "tumbleweed",   # rolling
    "leap/15.7",
    "leap/15.6",
    "leap/15.5",
]
DEFAULT_RELEASE = "tumbleweed"
RELEASE_LABELS = {
    "tumbleweed": "Tumbleweed (Rolling) ★",
    "leap/15.7":  "Leap 15.7 (Stable)",
    "leap/15.6":  "Leap 15.6 (Oldstable)",
    "leap/15.5":  "Leap 15.5",
}
TEST_PATH = "tumbleweed/repo/oss/repodata/repomd.xml"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    """Dynamic test path depending on tumbleweed vs Leap release."""
    if not release or release == "tumbleweed":
        return "tumbleweed/repo/oss/repodata/repomd.xml"
    ver = release.split("/")[-1]   # handles "leap/15.6" → "15.6"
    return f"distribution/leap/{ver}/repo/oss/repodata/repomd.xml"


_MIRROR_HTML_URL = "https://mirrors.opensuse.org/"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirror.rackspace.com/opensuse/",          "country": "United States","cc": "us"},
    {"url": "https://mirrors.kernel.org/opensuse/",             "country": "United States","cc": "us"},
    {"url": "https://opensuse.mirror.lrz.de/",                 "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.fau.de/opensuse/",                     "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.netcologne.de/opensuse/",           "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.halifax.rwth-aachen.de/opensuse/",    "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.selfnet.de/opensuse/",              "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.gwdg.de/pub/linux/misc/opensuse/",    "country": "Germany",     "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/opensuse/",             "country": "Denmark",     "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/opensuse/",          "country": "Sweden",      "cc": "se"},
    {"url": "https://ftp.nsc.liu.se/pub/opensuse/",             "country": "Sweden",      "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/opensuse/","country": "Netherlands", "cc": "nl"},
    {"url": "https://mirror.i3d.net/pub/opensuse/",             "country": "Netherlands", "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/ftp.opensuse.org/",  "country": "Belgium",     "cc": "be"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/openSUSE/",     "country": "Japan",       "cc": "jp"},
    {"url": "https://ftp.riken.jp/Linux/opensuse/",             "country": "Japan",       "cc": "jp"},
    {"url": "https://mirrors.aliyun.com/opensuse/",             "country": "China",       "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/opensuse/",  "country": "China",       "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/opensuse/",            "country": "China",       "cc": "cn"},
    {"url": "https://mirror.aarnet.edu.au/pub/opensuse/",       "country": "Australia",   "cc": "au"},
    {"url": "https://mirror.optus.net/opensuse/",               "country": "Australia",   "cc": "au"},
    {"url": "https://mirror.init7.net/opensuse/",               "country": "Switzerland", "cc": "ch"},
    {"url": "https://mirrors.ircam.fr/pub/opensuse/",           "country": "France",      "cc": "fr"},
    {"url": "https://ftp.lip6.fr/pub/linux/distributions/opensuse/","country":"France",  "cc": "fr"},
    {"url": "https://mirror.its.dal.ca/opensuse/",              "country": "Canada",      "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/opensuse/",     "country": "Canada",      "cc": "ca"},
    {"url": "https://mirror.sg.gs/opensuse/",                   "country": "Singapore",   "cc": "sg"},
    {"url": "https://mirrors.nipa.cloud/opensuse/",             "country": "South Korea", "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/opensuse/",                "country": "South Korea", "cc": "kr"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/opensuse/",       "country": "Poland",      "cc": "pl"},
    {"url": "https://mirror.karneval.cz/pub/linux/opensuse/",   "country": "Czech Republic","cc": "cz"},
    {"url": "https://opensuse.mirror.garr.it/mirrors/opensuse/","country":"Italy",       "cc": "it"},
    {"url": "https://mirror.unl.edu/opensuse/",                 "country": "United States","cc": "us"},
    # Turkey
    {"url": "https://mirror.alastyr.com/opensuse/opensuse/",    "country": "Turkey",      "cc": "tr"},
    {"url": "https://mirror.rackdc.com/opensuse/",              "country": "Turkey",      "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/opensuse/", "country": "Finland",     "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/opensuse/",            "country": "Norway",      "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/opensuse/",        "country": "Greece",      "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/opensuse/",                "country": "Romania",     "cc": "ro"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/opensuse/",            "country": "Ukraine",     "cc": "ua"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/mirrors/ftp.opensuse.org/opensuse/", "country": "Hungary", "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/opensuse/",               "country": "Russia",      "cc": "ru"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/opensuse/",          "country": "India",       "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/opensuse/",         "country": "Indonesia",   "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/opensuse/",             "country": "New Zealand", "cc": "nz"},
    # Brazil (extra)
    {"url": "https://opensuse.c3sl.ufpr.br/",                   "country": "Brazil",      "cc": "br"},
    # Mexico
    {"url": "https://mirror.akira.network/opensuse/",           "country": "Mexico",      "cc": "mx"},
    # South Africa
    {"url": "https://opensuse.mirror.ac.za/",                   "country": "South Africa","cc": "za"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/opensuse/",                "country": "Portugal",    "cc": "pt"},
]


def _scrape_mirrors_html(html: str) -> list[dict]:
    """Parse the mirrors.opensuse.org HTML table."""
    entries = []
    # Look for table rows with mirror links
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.DOTALL)
    for row in rows:
        url_m = re.search(r'href="(https?://[^"]+)"', row)
        country_m = re.search(r'<td[^>]*>\s*([A-Z][a-zA-Z ]+)\s*</td>', row)
        if url_m:
            url = url_m.group(1)
            country = country_m.group(1).strip() if country_m else "--"
            cc = _infer_cc_from_url(url)
            entries.append({"url": url, "country": country, "cc": cc})
    return entries


def _infer_cc_from_url(url: str) -> str:
    m = re.search(r"\.([a-z]{2})(?:/|$|:)", url.lower())
    if m:
        tld = m.group(1)
        if tld not in ("com", "net", "org", "edu", "gov", "io"):
            return tld
    return ""


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRROR_HTML_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        mirrors = _scrape_mirrors_html(html)
    except Exception:
        pass

    if not mirrors:
        mirrors = _FALLBACK_MIRRORS

    # Determine test_path based on release
    if release == "tumbleweed":
        t_path = "tumbleweed/repo/oss/repodata/repomd.xml"
    else:
        ver = release.split("/")[-1]
        t_path = f"distribution/leap/{ver}/repo/oss/repodata/repomd.xml"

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
            distro="opensuse",
            release=release,
        ))
    return entries
