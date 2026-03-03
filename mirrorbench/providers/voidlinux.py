"""
Void Linux mirror provider.

Void Linux is a rolling-release independent distribution using XBPS.
Official repositories:
  https://repo-fastly.voidlinux.org/ (Fastly CDN)
  https://alpha.de.repo.voidlinux.org/ (official mirror, Germany)

Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Void Linux"
RELEASES: list[str] = []   # rolling – no versioned releases
DEFAULT_RELEASE = ""
# Informational only; get_test_path() is used by the runner
TEST_PATH = "current/x86_64-repodata"


def get_test_path(release: str = "") -> str:
    return "current/x86_64-repodata"


_MIRRORS_API_URL = "https://mirrors.voidlinux.org/api/mirrors"

_FALLBACK_MIRRORS: list[dict] = [
    # Official
    {"url": "https://repo-fastly.voidlinux.org/",                 "country": "Global",        "cc": ""},
    {"url": "https://alpha.de.repo.voidlinux.org/",               "country": "Germany",       "cc": "de"},
    # Europe
    {"url": "https://ftp.fau.de/void/",                           "country": "Germany",       "cc": "de"},
    {"url": "https://ftp.wrz.de/pub/void-packages/",              "country": "Germany",       "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/voidlinux/",              "country": "Denmark",       "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/voidlinux/",           "country": "Sweden",        "cc": "se"},
    {"url": "https://mirror.leaseweb.net/voidlinux/",             "country": "Netherlands",   "cc": "nl"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/voidlinux/", "country": "Netherlands",   "cc": "nl"},
    {"url": "https://void.cijber.net/",                           "country": "Netherlands",   "cc": "nl"},
    {"url": "https://mirror.ette.biz/voidlinux/",                 "country": "Netherlands",   "cc": "nl"},
    {"url": "https://mirror.init7.net/voidlinux/",                "country": "Switzerland",   "cc": "ch"},
    {"url": "https://voidlinux.mirror.garr.it/",                  "country": "Italy",         "cc": "it"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/void-linux/",       "country": "Poland",        "cc": "pl"},
    {"url": "https://mirrors.m247.ro/voidlinux/",                 "country": "Romania",       "cc": "ro"},
    {"url": "https://mirror.mirohost.net/voidlinux/",             "country": "Ukraine",       "cc": "ua"},
    {"url": "https://mirror.terrahost.no/voidlinux/",             "country": "Norway",        "cc": "no"},
    {"url": "https://mirror.yandex.ru/mirrors/voidlinux/",        "country": "Russia",        "cc": "ru"},
    {"url": "https://mirrors.nfsi.pt/voidlinux/",                 "country": "Portugal",      "cc": "pt"},
    # Turkey
    {"url": "https://mirror.alastyr.com/voidlinux/",              "country": "Turkey",        "cc": "tr"},
    # Asia-Pacific
    {"url": "https://mirrors.aliyun.com/voidlinux/",              "country": "China",         "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/voidlinux/",    "country": "China",         "cc": "cn"},
    {"url": "https://mirrors.bfsu.edu.cn/voidlinux/",             "country": "China",         "cc": "cn"},
    {"url": "https://mirror.aarnet.edu.au/pub/voidlinux/",        "country": "Australia",     "cc": "au"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/void-linux/",      "country": "Japan",         "cc": "jp"},
    {"url": "https://ftp.kaist.ac.kr/void-linux/",                "country": "South Korea",   "cc": "kr"},
    {"url": "https://mirror.sg.gs/voidlinux/",                    "country": "Singapore",     "cc": "sg"},
    {"url": "https://mirror.cse.iitk.ac.in/voidlinux/",          "country": "India",         "cc": "in"},
    {"url": "https://mirror.fsmg.org.nz/voidlinux/",              "country": "New Zealand",   "cc": "nz"},
    # Americas
    {"url": "https://mirrors.servercentral.com/voidlinux/",       "country": "United States", "cc": "us"},
    {"url": "https://mirror.clarkson.edu/voidlinux/",             "country": "United States", "cc": "us"},
    {"url": "https://voidlinux.c3sl.ufpr.br/",                    "country": "Brazil",        "cc": "br"},
    {"url": "https://mirror.akira.network/voidlinux/",            "country": "Mexico",        "cc": "mx"},
    # Africa
    {"url": "https://voidlinux.mirror.ac.za/",                    "country": "South Africa",  "cc": "za"},
]


def fetch_mirrors(release: str = "") -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _MIRRORS_API_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                url = item.get("url", "").strip()
                if not url or not url.startswith("http"):
                    continue
                country = item.get("location", item.get("country", "--"))
                cc = item.get("country_code", "")
                mirrors.append({"url": url.rstrip("/") + "/", "country": country, "cc": cc})
        elif isinstance(data, dict):
            for item in data.get("mirrors", []):
                if isinstance(item, dict):
                    url = item.get("url", "").strip()
                    if url and url.startswith("http"):
                        mirrors.append({
                            "url": url.rstrip("/") + "/",
                            "country": item.get("location", item.get("country", "--")),
                            "cc": item.get("country_code", ""),
                        })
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
            distro="voidlinux",
            release="",
        ))
    return entries
