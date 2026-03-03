"""
Debian mirror provider.

Fetches from the official Debian mirror list JSON:
  https://mirror-master.debian.org/status/mirror.json

This provides country codes, URLs, and mirror status.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Debian"
RELEASES = [
    "forky",    # 14 (testing)
    "trixie",   # 13 (stable — released Jun 2025)
    "bookworm", # 12 (oldstable)
    "bullseye", # 11 (LTS)
    "sid",      # unstable
]
DEFAULT_RELEASE = "trixie"
RELEASE_LABELS = {
    "forky":    "14 Forky (Testing)",
    "trixie":   "13 Trixie (Stable) ★",
    "bookworm": "12 Bookworm (Oldstable)",
    "bullseye": "11 Bullseye (LTS)",
    "sid":      "Sid (Unstable)",
}
TEST_PATH = "dists/{release}/Release"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    return f"dists/{release}/Release"


_MIRROR_JSON_URL = "https://mirror-master.debian.org/status/mirror.json"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://deb.debian.org/debian/",               "country": "Global",        "cc": ""},
    {"url": "https://ftp.de.debian.org/debian/",            "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.fr.debian.org/debian/",            "country": "France",        "cc": "fr"},
    {"url": "https://ftp.uk.debian.org/debian/",            "country": "United Kingdom","cc": "gb"},
    {"url": "https://ftp.us.debian.org/debian/",            "country": "United States", "cc": "us"},
    {"url": "https://ftp.jp.debian.org/debian/",            "country": "Japan",         "cc": "jp"},
    {"url": "https://ftp.au.debian.org/debian/",            "country": "Australia",     "cc": "au"},
    {"url": "https://ftp.br.debian.org/debian/",            "country": "Brazil",        "cc": "br"},
    {"url": "https://ftp.nl.debian.org/debian/",            "country": "Netherlands",   "cc": "nl"},
    {"url": "https://ftp.se.debian.org/debian/",            "country": "Sweden",        "cc": "se"},
    {"url": "https://ftp.it.debian.org/debian/",            "country": "Italy",         "cc": "it"},
    {"url": "https://ftp.es.debian.org/debian/",            "country": "Spain",         "cc": "es"},
    {"url": "https://ftp.pl.debian.org/debian/",            "country": "Poland",        "cc": "pl"},
    {"url": "https://ftp.at.debian.org/debian/",            "country": "Austria",       "cc": "at"},
    {"url": "https://ftp.ch.debian.org/debian/",            "country": "Switzerland",   "cc": "ch"},
    {"url": "https://ftp.be.debian.org/debian/",            "country": "Belgium",       "cc": "be"},
    {"url": "https://ftp.cz.debian.org/debian/",            "country": "Czech Republic","cc": "cz"},
    {"url": "https://ftp.ru.debian.org/debian/",            "country": "Russia",        "cc": "ru"},
    {"url": "https://ftp.cn.debian.org/debian/",            "country": "China",         "cc": "cn"},
    {"url": "https://ftp.kr.debian.org/debian/",            "country": "South Korea",   "cc": "kr"},
    {"url": "https://ftp.tw.debian.org/debian/",            "country": "Taiwan",        "cc": "tw"},
    {"url": "https://mirrors.aliyun.com/debian/",           "country": "China",         "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/debian/","country": "China",         "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/debian/",          "country": "China",         "cc": "cn"},
    {"url": "https://mirror.init7.net/debian/",             "country": "Switzerland",   "cc": "ch"},
    {"url": "https://mirrors.dotsrc.org/debian/",           "country": "Denmark",       "cc": "dk"},
    {"url": "https://mirror.hetzner.com/debian/packages/", "country": "Germany",       "cc": "de"},
    {"url": "https://mirrors.kernel.org/debian/",           "country": "United States", "cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/debian/","country": "United States","cc": "us"},
    {"url": "https://ftp.acc.umu.se/debian/",               "country": "Sweden",        "cc": "se"},
    {"url": "https://debian.mirror.lrz.de/debian/",         "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.nluug.nl/debian/",                 "country": "Netherlands",   "cc": "nl"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/Debian/debian/","country":"Japan",      "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/debian/",     "country": "Australia",     "cc": "au"},
    {"url": "https://mirror.optus.net/debian/",             "country": "Australia",     "cc": "au"},
    {"url": "https://mirror.globo.com/debian/",             "country": "Brazil",        "cc": "br"},
    {"url": "https://ftp.unicamp.br/pub/debian/",           "country": "Brazil",        "cc": "br"},
    # Turkey
    {"url": "https://ftp.tr.debian.org/debian/",            "country": "Turkey",        "cc": "tr"},
    {"url": "https://mirror.alastyr.com/debian/debian/",    "country": "Turkey",        "cc": "tr"},
    # Finland
    {"url": "https://ftp.fi.debian.org/debian/",            "country": "Finland",       "cc": "fi"},
    # Norway
    {"url": "https://ftp.no.debian.org/debian/",            "country": "Norway",        "cc": "no"},
    # Portugal
    {"url": "https://ftp.pt.debian.org/debian/",            "country": "Portugal",      "cc": "pt"},
    # Greece
    {"url": "https://ftp.gr.debian.org/debian/",            "country": "Greece",        "cc": "gr"},
    # Romania
    {"url": "https://ftp.ro.debian.org/debian/",            "country": "Romania",       "cc": "ro"},
    # Hungary
    {"url": "https://ftp.hu.debian.org/debian/",            "country": "Hungary",       "cc": "hu"},
    # Slovakia
    {"url": "https://ftp.sk.debian.org/debian/",            "country": "Slovakia",      "cc": "sk"},
    # Bulgaria
    {"url": "https://ftp.bg.debian.org/debian/",            "country": "Bulgaria",      "cc": "bg"},
    # Ukraine
    {"url": "https://ftp.ua.debian.org/debian/",            "country": "Ukraine",       "cc": "ua"},
    # Ireland
    {"url": "https://ftp.ie.debian.org/debian/",            "country": "Ireland",       "cc": "ie"},
    # India
    {"url": "https://ftp.in.debian.org/debian/",            "country": "India",         "cc": "in"},
    # New Zealand
    {"url": "https://ftp.nz.debian.org/debian/",            "country": "New Zealand",   "cc": "nz"},
    # Argentina
    {"url": "https://ftp.ar.debian.org/debian/",            "country": "Argentina",     "cc": "ar"},
    # Mexico
    {"url": "https://ftp.mx.debian.org/debian/",            "country": "Mexico",        "cc": "mx"},
    # Colombia
    {"url": "https://ftp.co.debian.org/debian/",            "country": "Colombia",      "cc": "co"},
    # South Africa
    {"url": "https://ftp.za.debian.org/debian/",            "country": "South Africa",  "cc": "za"},
    # Egypt
    {"url": "http://mirror.1000mbps.com/debian/",           "country": "Egypt",         "cc": "eg"},
    # Indonesia
    {"url": "https://kartolo.sby.datautama.net.id/debian/", "country": "Indonesia",     "cc": "id"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/debian/",        "country": "Vietnam",       "cc": "vn"},
    # Thailand
    {"url": "https://mirror.kku.ac.th/debian/",             "country": "Thailand",      "cc": "th"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/debian/",         "country": "Malaysia",      "cc": "my"},
    # Pakistan
    {"url": "https://mirror.ubit.edu.pk/debian/",           "country": "Pakistan",      "cc": "pk"},
    # Iceland
    {"url": "https://ftp.is.debian.org/debian/",            "country": "Iceland",       "cc": "is"},
    # Additional European
    {"url": "https://ftp.hr.debian.org/debian/",            "country": "Croatia",       "cc": "hr"},
    {"url": "https://ftp.si.debian.org/debian/",            "country": "Slovenia",      "cc": "si"},
    {"url": "https://mirror.yandex.ru/debian/",             "country": "Russia",        "cc": "ru"},
]


def _parse_mirror_json(data: list) -> list[dict]:
    results = []
    for entry in data:
        http_sites = entry.get("http", [])
        https_sites = entry.get("https", http_sites)
        country = entry.get("country", "--")
        cc = entry.get("country_code", entry.get("iso_country_code", "")).lower()
        for site in (https_sites or http_sites or []):
            url = site.get("site_url", "") or site.get("url", "")
            if url and url.startswith("http"):
                results.append({"url": url.rstrip("/") + "/", "country": country, "cc": cc})
    return results


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRROR_JSON_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        if isinstance(data, list):
            mirrors = _parse_mirror_json(data)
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
            distro="debian",
            release=release,
        ))
    return entries
