"""
Ubuntu mirror provider.

Fetches mirrors from:
  https://launchpad.net/ubuntu/+archivemirrors-rss (JSON-like RSS)
  Fallback: the plain-text mirror list from Launchpad API.

We use the official Ubuntu mirror status JSON endpoint which returns
structured data including country codes and URLs.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Ubuntu"
RELEASES = [
    "plucky",   # 25.04
    "noble",    # 24.04 LTS
    "oracular", # 24.10
    "jammy",    # 22.04 LTS
    "focal",    # 20.04 LTS
    "mantic",   # 23.10 (EOL)
    "lunar",    # 23.04 (EOL)
]
DEFAULT_RELEASE = "noble"
RELEASE_LABELS = {
    "plucky":   "25.04 (Plucky Puffin)",
    "noble":    "24.04 LTS (Noble Numbat) ★",
    "oracular": "24.10 (Oracular Oriole)",
    "jammy":    "22.04 LTS (Jammy Jellyfish) ★",
    "focal":    "20.04 LTS (Focal Fossa)",
    "mantic":   "23.10 (Mantic Minotaur)",
    "lunar":    "23.04 (Lunar Lobster)",
}
TEST_PATH = "dists/{release}/Release"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return f"dists/{release}/Release"


# Ubuntu mirror list (country-tagged CSV from Launchpad)
_MIRROR_LIST_URL = (
    "https://launchpad.net/ubuntu/+archivemirrors-rss"
)

# Fallback flat list shipped for offline / parse failure situations
_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://archive.ubuntu.com/ubuntu/",        "country": "Global",       "cc": ""},
    {"url": "https://mirror.enzu.com/ubuntu/",           "country": "United States","cc": "us"},
    {"url": "https://mirror.us.leaseweb.net/ubuntu/",   "country": "United States","cc": "us"},
    {"url": "https://ubuntu.mirror.constant.com/",       "country": "United States","cc": "us"},
    {"url": "https://mirror.pit.teraswitch.com/ubuntu/","country": "United States","cc": "us"},
    {"url": "https://mirrors.kernel.org/ubuntu/",        "country": "United States","cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/ubuntu/","country":"United States","cc":"us"},
    {"url": "https://mirror.lstn.net/ubuntu/",           "country": "United States","cc": "us"},
    {"url": "https://ftp.halifax.rwth-aachen.de/ubuntu/","country": "Germany",     "cc": "de"},
    {"url": "https://mirror.selfnet.de/ubuntu/",         "country": "Germany",     "cc": "de"},
    {"url": "https://ubuntu.mirror.lrz.de/ubuntu/",     "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.netcologne.de/ubuntu/",      "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.uni-kl.de/pub/linux/ubuntu/",  "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.wtnet.de/ubuntu/",           "country": "Germany",     "cc": "de"},
    {"url": "https://ubuntu.mirror.garr.it/ubuntu/",    "country": "Italy",       "cc": "it"},
    {"url": "https://ubuntu.mirror.pop-sc.rnp.br/ubuntu/","country":"Brazil",     "cc": "br"},
    {"url": "https://mirror.ufscar.br/ubuntu/",          "country": "Brazil",     "cc": "br"},
    {"url": "https://ubuntu.c3sl.ufpr.br/ubuntu/",       "country": "Brazil",     "cc": "br"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/ubuntu/", "country": "Japan",      "cc": "jp"},
    {"url": "https://ftp.riken.jp/Linux/ubuntu/",        "country": "Japan",      "cc": "jp"},
    {"url": "https://mirrors.aliyun.com/ubuntu/",        "country": "China",      "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/ubuntu/","country":"China",     "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/ubuntu/",       "country": "China",      "cc": "cn"},
    {"url": "https://mirror.aarnet.edu.au/pub/ubuntu/archive/","country":"Australia","cc":"au"},
    {"url": "https://mirror.optus.net/ubuntu/",          "country": "Australia",  "cc": "au"},
    {"url": "https://ubuntu.mirror.digitalpacific.com.au/ubuntu/","country":"Australia","cc":"au"},
    {"url": "https://mirror.ubuntu.ikoula.com/ubuntu/", "country": "France",     "cc": "fr"},
    {"url": "https://mirror.crexio.com/ubuntu/",         "country": "Sweden",     "cc": "se"},
    {"url": "https://ftp.acc.umu.se/ubuntu/",            "country": "Sweden",     "cc": "se"},
    {"url": "https://mirror.nsc.liu.se/ubuntu/",         "country": "Sweden",     "cc": "se"},
    {"url": "https://mirror.hetzner.com/ubuntu/packages/","country":"Germany",    "cc": "de"},
    {"url": "https://ftp.belnet.be/ubuntu/",             "country": "Belgium",    "cc": "be"},
    {"url": "https://mirrors.dotsrc.org/ubuntu/",        "country": "Denmark",    "cc": "dk"},
    {"url": "https://mirror.freethought-internet.co.uk/ubuntu/","country":"United Kingdom","cc":"gb"},
    {"url": "https://mirror.bytemark.co.uk/ubuntu/",    "country": "United Kingdom","cc": "gb"},
    {"url": "https://ubuntu.mirror.cambrium.nl/ubuntu/","country": "Netherlands", "cc": "nl"},
    {"url": "https://ftp.nluug.nl/ubuntu/",              "country": "Netherlands", "cc": "nl"},
    {"url": "https://mirror.i3d.net/pub/ubuntu/",        "country": "Netherlands", "cc": "nl"},
    {"url": "https://ubuntumirror.globo.com/ubuntu/",    "country": "Brazil",     "cc": "br"},
    {"url": "https://mirror.poliwangi.ac.id/ubuntu/",    "country": "Indonesia",  "cc": "id"},
    {"url": "https://kartolo.sby.datautama.net.id/ubuntu/","country":"Indonesia",  "cc": "id"},
    {"url": "https://mirror.biznetgio.com/ubuntu/",      "country": "Indonesia",  "cc": "id"},
    {"url": "https://mirrors.nipa.cloud/ubuntu/",        "country": "South Korea","cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/ubuntu/",           "country": "South Korea","cc": "kr"},
    {"url": "https://mirror.kakao.com/ubuntu/",          "country": "South Korea","cc": "kr"},
    {"url": "https://mirror.sg.gs/ubuntu/",              "country": "Singapore",  "cc": "sg"},
    {"url": "https://mirror.0x.sg/ubuntu/",              "country": "Singapore",  "cc": "sg"},
    {"url": "https://mirror.nus.edu.sg/ubuntu/",         "country": "Singapore",  "cc": "sg"},
    {"url": "https://ubuntu.mirror.santricity.com/ubuntu/","country":"United States","cc":"us"},
    {"url": "https://mirrors.ocf.berkeley.edu/ubuntu/", "country": "United States","cc": "us"},
    {"url": "https://mirror.arizona.edu/ubuntu/",        "country": "United States","cc": "us"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/ubuntu/","country":"China",     "cc": "cn"},
    {"url": "https://mirror.init7.net/ubuntu/",          "country": "Switzerland","cc": "ch"},
    {"url": "https://ubuntu.ch.dnsaxe.net/ubuntu/",      "country": "Switzerland","cc": "ch"},
    {"url": "https://mirrors.ubuntu.com/mirrors.txt",    "country": "Global",     "cc": ""},
    # Turkey
    {"url": "http://tr.archive.ubuntu.com/ubuntu/",      "country": "Turkey",     "cc": "tr"},
    {"url": "https://mirror.alastyr.com/ubuntu/ubuntu/", "country": "Turkey",     "cc": "tr"},
    {"url": "https://mirror.netinternet.com.tr/ubuntu/", "country": "Turkey",     "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/ubuntu/", "country": "Finland", "cc": "fi"},
    {"url": "https://mirror.kapsi.fi/ubuntu/",           "country": "Finland",    "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/ubuntu/",       "country": "Norway",     "cc": "no"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/ubuntu/",           "country": "Portugal",   "cc": "pt"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/ubuntu/",   "country": "Greece",     "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/ubuntu/",           "country": "Romania",    "cc": "ro"},
    # Hungary
    {"url": "https://mirrors.crysys.hu/ubuntu/",         "country": "Hungary",    "cc": "hu"},
    # Czech Republic
    {"url": "https://mirrors.nic.cz/ubuntu/",            "country": "Czech Republic","cc": "cz"},
    # Slovakia
    {"url": "https://mirrors.nic.sk/ubuntu/",            "country": "Slovakia",   "cc": "sk"},
    # Bulgaria
    {"url": "https://mirrors.ludost.net/ubuntu/",        "country": "Bulgaria",   "cc": "bg"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/ubuntu/",       "country": "Ukraine",    "cc": "ua"},
    # Ireland
    {"url": "https://ftp.heanet.ie/mirrors/ubuntu/",     "country": "Ireland",    "cc": "ie"},
    # Israel
    {"url": "https://mirror.isoc.org.il/pub/ubuntu/",    "country": "Israel",     "cc": "il"},
    # South Africa
    {"url": "https://ubuntu.mirror.ac.za/ubuntu/",       "country": "South Africa","cc": "za"},
    {"url": "https://mirror.wits.ac.za/ubuntu/",         "country": "South Africa","cc": "za"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/ubuntu/",    "country": "India",      "cc": "in"},
    {"url": "https://mirrors.piconets.webwerks.in/ubuntu-mirror/ubuntu/", "country": "India", "cc": "in"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/ubuntu/",     "country": "Vietnam",    "cc": "vn"},
    # Thailand
    {"url": "https://mirror.kku.ac.th/ubuntu/",          "country": "Thailand",   "cc": "th"},
    {"url": "https://mirrors.issp.co.th/ubuntu/",        "country": "Thailand",   "cc": "th"},
    # Pakistan
    {"url": "https://mirror.ubit.edu.pk/ubuntu/",        "country": "Pakistan",   "cc": "pk"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/ubuntu/",        "country": "New Zealand","cc": "nz"},
    # Mexico
    {"url": "https://mirror.akira.network/ubuntu/",      "country": "Mexico",     "cc": "mx"},
    # Argentina
    {"url": "https://ubuntu.zero.com.ar/ubuntu/",        "country": "Argentina",  "cc": "ar"},
    # Chile
    {"url": "https://ubuntu.pmc.cl/ubuntu/",             "country": "Chile",      "cc": "cl"},
    # Colombia
    {"url": "https://ubuntu.uniandes.edu.co/ubuntu/",    "country": "Colombia",   "cc": "co"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/ubuntu/",      "country": "Malaysia",   "cc": "my"},
    # Philippines
    {"url": "https://mirror.rise.ph/ubuntu/",            "country": "Philippines", "cc": "ph"},
    # Taiwan (extra)
    {"url": "https://ftp.ubuntu-tw.org/mirror/ubuntu/",  "country": "Taiwan",     "cc": "tw"},
    # Russia (extra)
    {"url": "https://mirror.yandex.ru/ubuntu/",          "country": "Russia",     "cc": "ru"},
    {"url": "https://mirror.corbina.net/ubuntu/",        "country": "Russia",     "cc": "ru"},
    # Poland (extra)
    {"url": "https://ftp.task.gda.pl/pub/linux/ubuntu/", "country": "Poland",     "cc": "pl"},
    {"url": "https://mirrors.nic.pl/ubuntu/",            "country": "Poland",     "cc": "pl"},
    # Austria
    {"url": "https://mirror.easyname.at/ubuntu/",        "country": "Austria",    "cc": "at"},
    # Spain (extra)
    {"url": "https://ubuntu.rediris.es/ubuntu/",         "country": "Spain",      "cc": "es"},
    # Egypt
    {"url": "https://mirror.ossplanet.net/ubuntu/",      "country": "Egypt",      "cc": "eg"},
]


def _parse_rss(xml_text: str) -> list[dict]:
    """Very minimal RSS/XML parser – extract <title> and <link> pairs."""
    import re
    entries = []
    items = re.findall(r"<item>(.*?)</item>", xml_text, re.DOTALL)
    for item in items:
        url_m = re.search(r"<link>(https?://[^<]+)</link>", item)
        country_m = re.search(r"<title>([^<]+)</title>", item)
        if url_m:
            url = url_m.group(1).strip()
            country = country_m.group(1).strip() if country_m else "--"
            # Try to extract country name (title is usually "Country - mirror name")
            cc = _infer_cc(url, country)
            entries.append({"url": url, "country": country, "cc": cc})
    return entries


def _infer_cc(url: str, country: str) -> str:
    """Best-effort country code from URL TLD or known country name."""
    from mirrorbench.core.models import COUNTRY_NAME_TO_CC
    if country:
        cc = COUNTRY_NAME_TO_CC.get(country.strip().lower(), "")
        if cc:
            return cc
    # Try TLD
    import re
    m = re.search(r"\.([a-z]{2})(?:/|$)", url.lower())
    if m:
        tld = m.group(1)
        if tld not in ("com", "net", "org", "edu", "gov", "io"):
            return tld
    return ""


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    """Fetch Ubuntu mirrors. Falls back to built-in list on any error."""
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRROR_LIST_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        mirrors = _parse_rss(body)
    except Exception:
        pass

    if not mirrors:
        mirrors = _FALLBACK_MIRRORS

    entries = []
    seen: set[str] = set()
    test_path = TEST_PATH.format(release=release)
    for m in mirrors:
        url = m["url"].rstrip("/") + "/"
        if url in seen or not url.startswith("http"):
            continue
        seen.add(url)
        entries.append(MirrorEntry(
            url=url,
            country=m.get("country", "--"),
            country_code=m.get("cc", ""),
            distro="ubuntu",
            release=release,
        ))
    return entries
