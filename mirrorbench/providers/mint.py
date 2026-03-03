"""
Linux Mint mirror provider.

Fetches from the official Mint mirror list:
  https://linuxmint.com/mirrors.php (HTML page)

Falls back to a comprehensive built-in list matching upstream's known mirrors.
"""
from __future__ import annotations

import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Linux Mint"
RELEASES = [
    "22.1", # Xia
    "22",   # Wilma
    "21.3", # Virginia
    "21.2", # Victoria
    "21.1", # Vera
    "21",   # Vanessa
    "20.3", # Una
]
DEFAULT_RELEASE = "22.1"
RELEASE_LABELS = {
    "22.1": "22.1 Xia ★",
    "22":   "22 Wilma",
    "21.3": "21.3 Virginia",
    "21.2": "21.2 Victoria",
    "21.1": "21.1 Vera",
    "21":   "21 Vanessa",
    "20.3": "20.3 Una",
}
TEST_PATH = "packages/pool/main/"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return "packages/pool/main/"


_MINT_MIRRORS_URL = "https://linuxmint.com/mirrors.php"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirrors.kernel.org/linuxmint/",           "country": "United States","cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/linuxmint/","country": "United States","cc": "us"},
    {"url": "https://mirror.rcg.sfu.ca/mirror/linuxmint/",    "country": "Canada",      "cc": "ca"},
    {"url": "https://mirror.csclub.uwaterloo.ca/linuxmint/",   "country": "Canada",      "cc": "ca"},
    {"url": "https://linuxmint.mirror.lrz.de/",                "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.fau.de/mint/",                         "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.netcologne.de/linuxmint/",          "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.gwdg.de/pub/linux/mint/",             "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.selfnet.de/linuxmint/",             "country": "Germany",     "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/linuxmint/",            "country": "Denmark",     "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/linuxmint.com/",    "country": "Sweden",      "cc": "se"},
    {"url": "https://mirror.nsc.liu.se/linuxmint/",             "country": "Sweden",      "cc": "se"},
    {"url": "https://ftp.nluug.nl/os/Linux/distr/linuxmint/",  "country": "Netherlands", "cc": "nl"},
    {"url": "https://mirror.i3d.net/pub/linuxmint/",            "country": "Netherlands", "cc": "nl"},
    {"url": "https://linuxmint.mirror.garr.it/mirrors/linuxmint/","country":"Italy",      "cc": "it"},
    {"url": "https://mirror.aarnet.edu.au/pub/linuxmint/",      "country": "Australia",  "cc": "au"},
    {"url": "https://mirror.optus.net/linuxmint/",              "country": "Australia",  "cc": "au"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/LinuxMint/",    "country": "Japan",       "cc": "jp"},
    {"url": "https://mirrors.aliyun.com/linuxmint/",            "country": "China",       "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/linuxmint/", "country": "China",       "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/linuxmint/",           "country": "China",       "cc": "cn"},
    {"url": "https://mirror.init7.net/linuxmint/",              "country": "Switzerland", "cc": "ch"},
    {"url": "https://mirrors.ircam.fr/pub/linuxmint/",          "country": "France",      "cc": "fr"},
    {"url": "https://mirror.its.dal.ca/linuxmint/",             "country": "Canada",      "cc": "ca"},
    {"url": "https://linuxmint.c3sl.ufpr.br/",                  "country": "Brazil",      "cc": "br"},
    {"url": "https://mirror.ufscar.br/linuxmint/",              "country": "Brazil",      "cc": "br"},
    {"url": "https://ftp.nsc.liu.se/pub/linuxmint/",            "country": "Sweden",      "cc": "se"},
    {"url": "https://mirror.sg.gs/linuxmint/",                  "country": "Singapore",   "cc": "sg"},
    {"url": "https://linuxmint.mirror.constant.com/",           "country": "United States","cc": "us"},
    {"url": "https://ftp.belnet.be/mirror/linuxmint/",          "country": "Belgium",     "cc": "be"},
    {"url": "https://mirror.karneval.cz/pub/linux/mint/",       "country": "Czech Republic","cc": "cz"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/mint/",           "country": "Poland",      "cc": "pl"},
    {"url": "https://mirror.kakao.com/linuxmint/",              "country": "South Korea", "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/linuxmint/linuxmint/", "country": "Turkey",      "cc": "tr"},
    {"url": "https://mirror.rackdc.com/linuxmint/",             "country": "Turkey",      "cc": "tr"},
    # Finland
    {"url": "https://www.nic.funet.fi/pub/linux/mint/",          "country": "Finland",     "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/linuxmint/",            "country": "Norway",      "cc": "no"},
    # Greece
    {"url": "https://ftp.ntua.gr/pub/linux/linuxmint/",          "country": "Greece",      "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/linuxmint/",                "country": "Romania",     "cc": "ro"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/mirrors/linuxmint/",         "country": "Hungary",     "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/linuxmint/",               "country": "Russia",      "cc": "ru"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/linuxmint/",            "country": "Ukraine",     "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/linuxmint/",          "country": "India",       "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/linuxmint/",         "country": "Indonesia",   "cc": "id"},
    # South Africa
    {"url": "https://linuxmint.mirror.ac.za/",                   "country": "South Africa","cc": "za"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/linuxmint/",             "country": "New Zealand", "cc": "nz"},
    # Mexico
    {"url": "https://mirror.akira.network/linuxmint/",           "country": "Mexico",      "cc": "mx"},
    # Argentina
    {"url": "https://mirrors.unc.edu.ar/linuxmint/",             "country": "Argentina",   "cc": "ar"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/linuxmint/",                "country": "Portugal",    "cc": "pt"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/linuxmint/",          "country": "Vietnam",     "cc": "vn"},
    # Thailand
    {"url": "https://mirror.kku.ac.th/linuxmint/",               "country": "Thailand",    "cc": "th"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/linuxmint/",           "country": "Malaysia",    "cc": "my"},
    # Philippines
    {"url": "https://mirror.rise.ph/linuxmint/",                  "country": "Philippines", "cc": "ph"},
    # Taiwan
    {"url": "https://ftp.cuhk.edu.hk/pub/Linux/linuxmint/",      "country": "Taiwan",      "cc": "tw"},
    # Israel
    {"url": "https://mirror.isoc.org.il/pub/linuxmint/",         "country": "Israel",      "cc": "il"},
    # Spain
    {"url": "https://ftp.cica.es/linuxmint/",                    "country": "Spain",       "cc": "es"},
    # Austria
    {"url": "https://mirror.easyname.at/linuxmint/",             "country": "Austria",     "cc": "at"},
    # Slovakia
    {"url": "https://mirrors.nic.sk/linuxmint/",                  "country": "Slovakia",    "cc": "sk"},
    # Bulgaria
    {"url": "https://mirrors.ludost.net/linuxmint/",              "country": "Bulgaria",    "cc": "bg"},
]


def _scrape_mint_mirrors(html: str) -> list[dict]:
    """Parse linuxmint.com/mirrors.php for mirror URLs and countries."""
    results = []
    # The page lists mirrors in table rows grouped by country
    country_blocks = re.split(r"<h[23][^>]*>([^<]+)</h[23]>", html)
    current_country = "--"
    for i, block in enumerate(country_blocks):
        block = block.strip()
        # Check if this is a country name (short text before URLs)
        if len(block) < 60 and not "http" in block:
            current_country = block.strip()
            continue
        # Extract HTTP/HTTPS links
        urls = re.findall(r'href="(https?://[^"]+)"', block)
        for url in urls:
            if any(kw in url for kw in ["linuxmint", "mint", "lmde"]):
                cc = _infer_cc(url, current_country)
                results.append({"url": url, "country": current_country, "cc": cc})
    return results


def _infer_cc(url: str, country: str) -> str:
    from mirrorbench.core.models import COUNTRY_NAME_TO_CC
    cc = COUNTRY_NAME_TO_CC.get(country.lower().strip(), "")
    if cc:
        return cc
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
            _MINT_MIRRORS_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        mirrors = _scrape_mint_mirrors(html)
    except Exception:
        pass

    if not mirrors:
        mirrors = _FALLBACK_MIRRORS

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
            distro="mint",
            release=release,
        ))
    return entries
