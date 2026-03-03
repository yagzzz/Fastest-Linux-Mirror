# mirrorbench providers package
"""
Provider plugin system.

Each provider module must expose:
    NAME: str                         – display name (e.g. "Ubuntu")
    RELEASES: list[str]               – available releases (empty if N/A)
    DEFAULT_RELEASE: str              – pre-selected release
    TEST_PATH: str                    – relative path for speed probe
    fetch_mirrors(release: str) -> list[MirrorEntry]
"""

from importlib import import_module
from typing import List

_PROVIDERS = ["ubuntu", "debian", "arch", "fedora", "opensuse", "mint",
              "rocky", "almalinux", "kali", "manjaro",
              "alpine", "centos", "voidlinux", "pardus"]


def available_providers() -> List[str]:
    return list(_PROVIDERS)


def get_provider(name: str):
    """Return the provider module for the given lowercase name."""
    if name not in _PROVIDERS:
        raise ValueError(f"Unknown provider: {name!r}")
    return import_module(f"mirrorbench.providers.{name}")
