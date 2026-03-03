"""
Arch Linux mirror provider.

Fetches from the official Arch mirrorlist JSON:
  https://archlinux.org/mirrors/status/json/

This is the authoritative source and provides country codes, scores,
protocols, and last-sync times.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Arch Linux"
RELEASES: list[str] = []          # Arch is rolling; no release selection
DEFAULT_RELEASE = ""
TEST_PATH = "core/os/x86_64/core.db"


def get_test_path(release: str = "") -> str:
    return "core/os/x86_64/core.db"


_MIRROR_JSON_URL = "https://archlinux.org/mirrors/status/json/"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirror.rackspace.com/archlinux/",      "country": "United States","cc": "us"},
    {"url": "https://mirrors.kernel.org/archlinux/",         "country": "United States","cc": "us"},
    {"url": "https://mirror.math.princeton.edu/pub/archlinux/","country":"United States","cc":"us"},
    {"url": "https://mirror.leaseweb.net/archlinux/",        "country": "Netherlands", "cc": "nl"},
    {"url": "https://mirror.puzzle.ch/archlinux/",           "country": "Switzerland", "cc": "ch"},
    {"url": "https://mirrors.dotsrc.org/archlinux/",         "country": "Denmark",     "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/archlinux/",      "country": "Sweden",      "cc": "se"},
    {"url": "https://mirror.netcologne.de/archlinux/",       "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.selfnet.de/archlinux/",          "country": "Germany",     "cc": "de"},
    {"url": "https://archlinux.mirror.lrz.de/",             "country": "Germany",     "cc": "de"},
    {"url": "https://ftp.fau.de/archlinux/",                 "country": "Germany",     "cc": "de"},
    {"url": "https://mirror.chaoticum.net/arch/",            "country": "Germany",     "cc": "de"},
    {"url": "https://mirrors.aliyun.com/archlinux/",         "country": "China",       "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/archlinux/","country":"China",       "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/archlinux/",        "country": "China",       "cc": "cn"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/ArchLinux/",  "country": "Japan",       "cc": "jp"},
    {"url": "https://mirror.archlinux.jp/",                  "country": "Japan",       "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/archlinux/",   "country": "Australia",   "cc": "au"},
    {"url": "https://mirror.optus.net/archlinux/",           "country": "Australia",   "cc": "au"},
    {"url": "https://mirror.sg.gs/archlinux/",               "country": "Singapore",   "cc": "sg"},
    {"url": "https://mirrors.nipa.cloud/archlinux/",         "country": "South Korea", "cc": "kr"},
    {"url": "https://ftp.kaist.ac.kr/ArchLinux/",            "country": "South Korea", "cc": "kr"},
    {"url": "https://mirror.cyberbits.eu/archlinux/",        "country": "France",      "cc": "fr"},
    {"url": "https://mirrors.ircam.fr/pub/archlinux/",       "country": "France",      "cc": "fr"},
    {"url": "https://mirror.f4st.host/archlinux/",           "country": "Hungary",     "cc": "hu"},
    {"url": "https://archlinux.mirror.garr.it/",             "country": "Italy",       "cc": "it"},
    {"url": "https://mirror.init7.net/archlinux/",           "country": "Switzerland", "cc": "ch"},
    {"url": "https://mirrors.njtpnj.com/archlinux/",         "country": "United States","cc": "us"},
    {"url": "https://geo.mirror.pkgbuild.com/",              "country": "Global",      "cc": ""},
    # Turkey
    {"url": "https://mirror.alastyr.com/archlinux/arch/",   "country": "Turkey",      "cc": "tr"},
    {"url": "https://mirror.rackdc.com/archlinux/",          "country": "Turkey",      "cc": "tr"},
    # Finland
    {"url": "https://mirror.fairway.ne.jp/archlinux/",      "country": "Japan",       "cc": "jp"},
    {"url": "https://mirror.archlinux.fi/",                  "country": "Finland",     "cc": "fi"},
    # Norway
    {"url": "https://mirror.archlinux.no/",                  "country": "Norway",      "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/archlinux/",   "country": "Greece",      "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/arch/",                 "country": "Romania",     "cc": "ro"},
    # Ukraine
    {"url": "https://archlinux.ip-connect.info/",            "country": "Ukraine",     "cc": "ua"},
    # Czech Republic
    {"url": "https://mirror.dkm.cz/archlinux/",             "country": "Czech Republic","cc": "cz"},
    # Slovakia
    {"url": "https://mirrors.nic.sk/archlinux/",             "country": "Slovakia",    "cc": "sk"},
    # Bulgaria
    {"url": "https://mirrors.ludost.net/archlinux/",         "country": "Bulgaria",    "cc": "bg"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/archlinux/",     "country": "India",       "cc": "in"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/archlinux/",      "country": "Vietnam",     "cc": "vn"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/archlinux/",     "country": "Indonesia",   "cc": "id"},
    # South Africa
    {"url": "https://archlinux.mirror.ac.za/",               "country": "South Africa","cc": "za"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/archlinux/",         "country": "New Zealand", "cc": "nz"},
    # Mexico
    {"url": "https://mirror.akira.network/archlinux/",       "country": "Mexico",      "cc": "mx"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/archlinux/",            "country": "Portugal",    "cc": "pt"},
    # Poland (extra)
    {"url": "https://mirror.onet.pl/pub/mirrors/archlinux/",  "country": "Poland",     "cc": "pl"},
    # Russia
    {"url": "https://mirror.yandex.ru/archlinux/",           "country": "Russia",      "cc": "ru"},
    # Thailand
    {"url": "https://mirror.kku.ac.th/archlinux/",           "country": "Thailand",    "cc": "th"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/archlinux/",       "country": "Malaysia",    "cc": "my"},
    # Spain
    {"url": "https://mirror.librelabucm.org/archlinux/",     "country": "Spain",       "cc": "es"},
    # Belgium (extra)
    {"url": "https://ftp.belnet.be/mirror/archlinux.org/",   "country": "Belgium",     "cc": "be"},
]


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRROR_JSON_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        raw_urls = data.get("urls", [])
        for item in raw_urls:
            url = item.get("url", "")
            if not url or not url.startswith("http"):
                continue
            country = item.get("country", "--")
            cc = item.get("country_code", "").lower()
            active = item.get("active", True)
            if not active:
                continue
            mirrors.append({"url": url, "country": country, "cc": cc})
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
            distro="arch",
            release="",
        ))
    return entries
