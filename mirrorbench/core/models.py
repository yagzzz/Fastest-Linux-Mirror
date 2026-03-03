"""
Data models for MirrorBench.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

# ISO country name → 2-letter code mapping (lowercase keys)
COUNTRY_NAME_TO_CC: dict[str, str] = {
    "afghanistan": "af", "albania": "al", "algeria": "dz", "andorra": "ad",
    "angola": "ao", "argentina": "ar", "armenia": "am", "australia": "au",
    "austria": "at", "azerbaijan": "az", "bahrain": "bh", "bangladesh": "bd",
    "belarus": "by", "belgium": "be", "bolivia": "bo", "bosnia and herzegovina": "ba",
    "brazil": "br", "bulgaria": "bg", "cambodia": "kh", "canada": "ca",
    "chile": "cl", "china": "cn", "colombia": "co", "costa rica": "cr",
    "croatia": "hr", "cuba": "cu", "cyprus": "cy", "czech republic": "cz",
    "czechia": "cz", "denmark": "dk", "ecuador": "ec", "egypt": "eg",
    "estonia": "ee", "ethiopia": "et", "finland": "fi", "france": "fr",
    "georgia": "ge", "germany": "de", "ghana": "gh", "greece": "gr",
    "guatemala": "gt", "hong kong": "hk", "hungary": "hu", "iceland": "is",
    "india": "in", "indonesia": "id", "iran": "ir", "iraq": "iq",
    "ireland": "ie", "israel": "il", "italy": "it", "japan": "jp",
    "jordan": "jo", "kazakhstan": "kz", "kenya": "ke", "south korea": "kr",
    "republic of korea": "kr", "korea": "kr", "kuwait": "kw", "kyrgyzstan": "kg",
    "latvia": "lv", "lebanon": "lb", "libya": "ly", "liechtenstein": "li",
    "lithuania": "lt", "luxembourg": "lu", "malaysia": "my", "malta": "mt",
    "mexico": "mx", "moldova": "md", "monaco": "mc", "mongolia": "mn",
    "morocco": "ma", "myanmar": "mm", "nepal": "np", "netherlands": "nl",
    "new zealand": "nz", "nigeria": "ng", "north korea": "kp", "norway": "no",
    "oman": "om", "pakistan": "pk", "palestine": "ps", "panama": "pa",
    "paraguay": "py", "peru": "pe", "philippines": "ph", "poland": "pl",
    "portugal": "pt", "qatar": "qa", "romania": "ro", "russia": "ru",
    "russian federation": "ru", "saudi arabia": "sa", "senegal": "sn",
    "serbia": "rs", "singapore": "sg", "slovakia": "sk", "slovenia": "si",
    "south africa": "za", "spain": "es", "sri lanka": "lk", "sweden": "se",
    "switzerland": "ch", "syria": "sy", "taiwan": "tw", "tajikistan": "tj",
    "tanzania": "tz", "thailand": "th", "tunisia": "tn", "turkey": "tr",
    "turkmenistan": "tm", "ukraine": "ua", "united arab emirates": "ae",
    "united kingdom": "gb", "uk": "gb", "united states": "us", "usa": "us",
    "us": "us", "uruguay": "uy", "uzbekistan": "uz", "venezuela": "ve",
    "vietnam": "vn", "vietnam, socialist republic of": "vn", "yemen": "ye",
    "zimbabwe": "zw", "global": "", "worldwide": "",
}


class MirrorStatus(Enum):
    PENDING  = auto()
    TESTING  = auto()
    DONE     = auto()
    ERROR    = auto()
    SKIPPED  = auto()


@dataclass
class MirrorEntry:
    url: str
    country: str = "--"
    country_code: str = ""          # ISO-3166-1 alpha-2 (lowercase)
    protocol: str = "https"
    distro: str = ""
    release: str = ""

    # runtime state
    status: MirrorStatus = MirrorStatus.PENDING
    latency_ms: Optional[float] = None    # TCP connect latency
    speed_mbps: Optional[float] = None   # rolling average MB/s
    instant_mbps: Optional[float] = None # last instantaneous MB/s sample
    error_msg: str = ""
    samples: list[float] = field(default_factory=list)  # speed sample history

    @property
    def flag_emoji(self) -> str:
        """Convert ISO country code to flag emoji."""
        code = self.country_code.upper()
        if len(code) != 2 or not code.isalpha():
            return "🌐"
        return chr(0x1F1E6 + ord(code[0]) - ord('A')) + \
               chr(0x1F1E6 + ord(code[1]) - ord('A'))

    @property
    def display_speed(self) -> str:
        if self.status == MirrorStatus.PENDING:
            return ""
        if self.status == MirrorStatus.TESTING:
            if self.instant_mbps is not None:
                return f"⟳ {self.instant_mbps:.2f} MB/s"
            return "Testing…"
        if self.status == MirrorStatus.ERROR:
            return f"Error: {self.error_msg[:30]}"
        if self.status == MirrorStatus.SKIPPED:
            return "Skipped"
        if self.speed_mbps is not None:
            return f"{self.speed_mbps:.2f} MB/s"
        return "—"

    @property
    def sort_key(self) -> float:
        """Higher is better. Pending/Error go last."""
        if self.speed_mbps is not None:
            return self.speed_mbps
        if self.instant_mbps is not None:
            return self.instant_mbps * 0.5   # partial credit while testing
        return -1.0

    def add_speed_sample(self, mbps: float) -> None:
        self.samples.append(mbps)
        # Rolling average over last 5 samples
        recent = self.samples[-5:]
        self.speed_mbps = sum(recent) / len(recent)
        self.instant_mbps = mbps
