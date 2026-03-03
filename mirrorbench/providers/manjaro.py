"""
Manjaro Linux mirror provider.

Fetches live mirror status from:
  https://repo.manjaro.org/status.json

Returns mirrors with their country, URL, and protocol info.
Falls back to a comprehensive built-in list.
"""
from __future__ import annotations

import json
import re
import urllib.request
import urllib.error
from typing import List

from mirrorbench.core.models import MirrorEntry

NAME = "Manjaro"
# Manjaro has branches, not traditional releases
RELEASES = ["stable", "testing", "unstable"]
DEFAULT_RELEASE = "stable"
RELEASE_LABELS = {
    "stable":   "Stable ★",
    "testing":  "Testing (RC)",
    "unstable": "Unstable (Edge)",
}
TEST_PATH = "{release}/core/x86_64/core.db"


def get_test_path(release: str = DEFAULT_RELEASE) -> str:
    branch = release if release in ("stable", "testing", "unstable") else "stable"
    return f"{branch}/core/x86_64/core.db"


_STATUS_JSON_URL = "https://repo.manjaro.org/status.json"

_FALLBACK_MIRRORS: list[dict] = [
    {"url": "https://mirror.math.princeton.edu/pub/manjaro/",     "country": "United States",  "cc": "us"},
    {"url": "https://mirrors.kernel.org/manjaro/",                "country": "United States",  "cc": "us"},
    {"url": "https://manjaro.mirror.constant.com/",               "country": "United States",  "cc": "us"},
    {"url": "https://mirror.its.dal.ca/manjaro/",                 "country": "Canada",         "cc": "ca"},
    {"url": "https://manjaro.mirror.lrz.de/",                     "country": "Germany",        "cc": "de"},
    {"url": "https://ftp.fau.de/manjaro/",                        "country": "Germany",        "cc": "de"},
    {"url": "https://mirror.netcologne.de/manjaro/",              "country": "Germany",        "cc": "de"},
    {"url": "https://mirrors.dotsrc.org/manjaro/",                "country": "Denmark",        "cc": "dk"},
    {"url": "https://ftp.acc.umu.se/mirror/manjaro/",             "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.nluug.nl/pub/os/Linux/distr/manjaro/",  "country": "Netherlands",    "cc": "nl"},
    {"url": "https://ftp.belnet.be/mirror/manjaro/",              "country": "Belgium",        "cc": "be"},
    {"url": "https://mirrors.ircam.fr/pub/manjaro/",              "country": "France",         "cc": "fr"},
    {"url": "https://manjaro.mirror.garr.it/mirrors/manjaro/",   "country": "Italy",          "cc": "it"},
    {"url": "https://mirror.init7.net/manjaro/",                  "country": "Switzerland",    "cc": "ch"},
    {"url": "https://ftp.icm.edu.pl/pub/Linux/manjaro/",          "country": "Poland",         "cc": "pl"},
    {"url": "https://ftp.nsc.liu.se/pub/manjaro/",                "country": "Sweden",         "cc": "se"},
    {"url": "https://ftp.jaist.ac.jp/pub/Linux/manjaro/",         "country": "Japan",          "cc": "jp"},
    {"url": "https://mirror.aarnet.edu.au/pub/manjaro/",          "country": "Australia",      "cc": "au"},
    {"url": "https://mirrors.aliyun.com/manjaro/",                "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.tuna.tsinghua.edu.cn/manjaro/",      "country": "China",          "cc": "cn"},
    {"url": "https://mirrors.ustc.edu.cn/manjaro/",               "country": "China",          "cc": "cn"},
    {"url": "https://mirror.sg.gs/manjaro/",                      "country": "Singapore",      "cc": "sg"},
    {"url": "https://mirror.kakao.com/manjaro/",                  "country": "South Korea",    "cc": "kr"},
    # Turkey
    {"url": "https://mirror.alastyr.com/manjaro/manjaro/",        "country": "Turkey",         "cc": "tr"},
    # Finland
    {"url": "https://ftp.funet.fi/pub/Linux/mirrors/manjaro/",    "country": "Finland",        "cc": "fi"},
    # Norway
    {"url": "https://mirror.terrahost.no/manjaro/",               "country": "Norway",         "cc": "no"},
    # Greece
    {"url": "https://ftp.cc.uoc.gr/pub/linux/manjaro/",           "country": "Greece",         "cc": "gr"},
    # Romania
    {"url": "https://mirrors.m247.ro/manjaro/",                   "country": "Romania",        "cc": "ro"},
    # Czech Republic
    {"url": "https://mirror.karneval.cz/pub/linux/manjaro/",      "country": "Czech Republic", "cc": "cz"},
    # Hungary
    {"url": "https://ftp.fsn.hu/pub/linux/manjaro/",              "country": "Hungary",        "cc": "hu"},
    # Russia
    {"url": "https://mirror.yandex.ru/manjaro/",                  "country": "Russia",         "cc": "ru"},
    # Ukraine
    {"url": "https://mirror.mirohost.net/manjaro/",               "country": "Ukraine",        "cc": "ua"},
    # India
    {"url": "https://mirror.cse.iitk.ac.in/manjaro/",            "country": "India",          "cc": "in"},
    # Indonesia
    {"url": "https://mirror.poliwangi.ac.id/manjaro/",            "country": "Indonesia",      "cc": "id"},
    # New Zealand
    {"url": "https://mirror.fsmg.org.nz/manjaro/",                "country": "New Zealand",    "cc": "nz"},
    # Brazil
    {"url": "https://manjaro.c3sl.ufpr.br/",                      "country": "Brazil",         "cc": "br"},
    # South Africa
    {"url": "https://manjaro.mirror.ac.za/",                      "country": "South Africa",   "cc": "za"},
    # Vietnam
    {"url": "https://mirror.bizflycloud.vn/manjaro/",             "country": "Vietnam",        "cc": "vn"},
    # Mexico
    {"url": "https://mirror.akira.network/manjaro/",              "country": "Mexico",         "cc": "mx"},
    # Portugal
    {"url": "https://mirrors.nfsi.pt/manjaro/",                   "country": "Portugal",       "cc": "pt"},
    # Taiwan
    {"url": "https://ftp.cuhk.edu.hk/pub/Linux/manjaro/",         "country": "Taiwan",         "cc": "tw"},
    # Malaysia
    {"url": "https://mirror.ubuntu.org.my/manjaro/",              "country": "Malaysia",       "cc": "my"},
]


def fetch_mirrors(release: str = DEFAULT_RELEASE) -> List[MirrorEntry]:
    mirrors: list[dict] = []
    try:
        req = urllib.request.Request(
            _STATUS_JSON_URL,
            headers={"User-Agent": "MirrorBench/1.0"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        # JSON is a list of mirror objects with: url, country, protocols, last_sync, etc.
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                url = item.get("url", "").strip()
                if not url or not url.startswith("http"):
                    continue
                country = item.get("country", "--")
                cc = item.get("country_code", "") or re.sub(
                    r"\.([a-z]{2})(?:/|$)", lambda m: m.group(1), url.lower()
                )[:2]
                mirrors.append({"url": url.rstrip("/") + "/", "country": country, "cc": cc})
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
            distro="manjaro",
            release=release,
        ))
    return entries
