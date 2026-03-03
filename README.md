# 🚀 Fastest Linux Mirror — Linux Mirror Speed Tester | Linux Yansı Hız Testi

<!-- SEO keywords: linux mirror speed test, fastest linux mirror, mirror speed tester,
     linux yansı hız testi, en hızlı linux yansısı, ubuntu mirror test, debian mirror test,
     arch linux mirror speed, fedora mirror speed, linux mirror benchmark, apt mirror speed,
     pacman mirror speed, dnf mirror speed, zypper mirror speed, mirror latency test,
     linux repository speed test, linux depo hız testi, pardus yansı hız testi,
     fastest apt mirror, fastest pacman mirror, best linux mirror, test mirror speed linux,
     linux mirror speed checker, mirror speed comparison, linux repo speed test tool,
     find fastest linux mirror, check mirror speed, mirror bandwidth test -->

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-orange?style=for-the-badge&logo=linux&logoColor=white" alt="Linux Mirror Speed Test Platform">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/GUI-PyQt6-green?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt6 GUI">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Distros-14-red?style=for-the-badge" alt="14 Linux Distros Supported">
</p>

<p align="center">
  <b>The fastest way to find your fastest Linux mirror.</b><br>
  <i>Linux dağıtımınız için en hızlı yansıyı (mirror) saniyeler içinde bulun.</i>
</p>

---

## 📖 What is Fastest Linux Mirror?

**Fastest Linux Mirror** is a desktop GUI application that tests the download speed of Linux distribution mirrors (repositories / yansılar) and ranks them in real time. It helps you find the **fastest mirror** for your distro so you can **speed up package downloads** (`apt`, `dnf`, `pacman`, `zypper`, `apk`, `xbps`).

> **Nedir?** Linux dağıtımınızın paket yansılarını (mirror) hız testine tabi tutar, en hızlısını gerçek zamanlı olarak sıralar ve bir tıkla `sources.list` / `mirrorlist` / `baseurl` yapılandırma kodunu kopyalamanıza olanak tanır.

### ✨ Key Features — Öne Çıkan Özellikler

| Feature | Description |
|---------|-------------|
| ⚡ **Real-time speed ranking** | Mirrors are re-sorted live as results come in |
| 🌍 **14 Linux distros supported** | Ubuntu, Debian, Arch, Fedora, openSUSE, Mint, Rocky, AlmaLinux, Kali, Manjaro, Alpine, CentOS Stream, Void Linux, Pardus |
| 🇹🇷 **Pardus desteği** | Türkiye'nin milli Linux dağıtımı dahil |
| 🏷️ **Release labels** | Friendly version names: "24.04 LTS (Noble Numbat) ★" |
| 📋 **One-click config copy** | Generates ready-to-paste `sources.list`, `mirrorlist`, or `baseurl` config |
| 🎨 **Dark UI** | Catppuccin-inspired dark theme, easy on the eyes |
| 🟢 **Top 10 highlight** | Fastest 10 mirrors highlighted in green |
| 🔒 **SSL-tolerant** | Tests mirrors even with expired/self-signed certificates |
| 🚫 **Zero telemetry** | No data sent anywhere. Pure local testing. |
| 🐧 **100% offline-capable** | Bundled fallback mirror lists — works even without upstream APIs |

---

## 🖥️ Screenshots — Ekran Görüntüleri

> _The app testing Ubuntu mirrors with real-time speed ranking:_

```
┌─ Fastest Linux Mirror ──────────────────────────────────────┐
│  Distro: [Ubuntu ▾]  Release: [24.04 LTS (Noble) ★ ▾]     │
│  [▶ Start Test]  [⏹ Stop]         Mirrors: 134             │
├─────────────────────────────────────────────────────────────┤
│  🇩🇪 Germany     ftp.fau.de/ubuntu/            42.8 MB/s  │
│  🇳🇱 Netherlands ftp.nluug.nl/ubuntu/          38.2 MB/s  │
│  🇹🇷 Turkey      mirror.alastyr.com/ubuntu/    35.1 MB/s  │
│  🇫🇷 France      mirrors.ircam.fr/ubuntu/      31.5 MB/s  │
│  ...                                                        │
├─────────────────────────────────────────────────────────────┤
│  Selected: https://ftp.fau.de/ubuntu/  [Apply] [Cancel]    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🐧 Supported Linux Distributions — Desteklenen Linux Dağıtımları

| Distro | Releases | Package Manager |
|--------|----------|-----------------|
| **Ubuntu** | 25.04, 24.04 LTS ★, 24.10, 22.04 LTS, 20.04 LTS | `apt` |
| **Debian** | 14 Forky, 13 Trixie ★, 12 Bookworm, 11 Bullseye, Sid | `apt` |
| **Linux Mint** | 22.1 Xia ★, 22, 21.3–20.3 | `apt` |
| **Arch Linux** | Rolling | `pacman` |
| **Manjaro** | Stable ★, Testing, Unstable | `pacman` |
| **Fedora** | 43 ★, 42, 41, 40, 39 | `dnf` |
| **openSUSE** | Tumbleweed ★, Leap 15.7, 15.6, 15.5 | `zypper` |
| **CentOS Stream** | Stream 10 ★, Stream 9 | `dnf` / `yum` |
| **Rocky Linux** | 9.6 ★, 9.5, 9.4, 8.10 | `dnf` / `yum` |
| **AlmaLinux** | 9.6 ★, 9.5, 9.4, 8.10 | `dnf` / `yum` |
| **Kali Linux** | Rolling ★, Last Snapshot | `apt` |
| **Alpine Linux** | 3.21 ★, 3.20, 3.19, 3.18, Edge | `apk` |
| **Void Linux** | Rolling | `xbps` |
| **Pardus** | 23 Yirmüç ★, 21 (LTS) | `apt` |

---

## ⚡ Quick Start — Hızlı Başlangıç

### One-liner (recommended)

```bash
git clone https://github.com/yagzzz/Fastest-Linux-Mirror.git
cd Fastest-Linux-Mirror
chmod +x run.sh
./run.sh
```

`run.sh` automatically creates a Python virtual environment, installs PyQt6, and launches the app.

### Manual Install — Manuel Kurulum

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install PyQt6
python mirrorbench_gui.py
```

### System Dependency — Sistem Bağımlılığı

On Debian/Ubuntu/Mint you may need:

```bash
sudo apt-get install -y libxcb-cursor0
```

---

## 🔧 How It Works — Nasıl Çalışır

1. **Mirror Discovery** — Fetches the mirror list from the distro's official API (Launchpad, MirrorBrain, archlinux.org, mirrorlist, etc.). Falls back to a bundled list of 50–100+ mirrors per distro.

2. **Speed Test** — Downloads a small metadata file (`Release`, `repomd.xml`, `core.db`, `APKINDEX.tar.gz`) from each mirror using HTTP Range requests (512 KB). Measures throughput in real time with rolling average.

3. **Live Ranking** — Mirrors are re-sorted every 400ms as new speed samples arrive. The top 10 are highlighted green.

4. **Config Generation** — Click a mirror → "Apply" → get a ready-to-paste config snippet for your distro's package manager.

> **Nasıl çalışır?** Her yansıdan küçük bir dosya indirerek hız ölçer, sonuçları gerçek zamanlı sıralar. Tıklayıp "Apply" deyince `sources.list` veya `mirrorlist` ayarınız hazır olur.

---

## 🌐 Mirror Coverage — Yansı Kapsama Alanı

Mirrors from **60+ countries** are included:

🇹🇷 Turkey · 🇩🇪 Germany · 🇺🇸 USA · 🇫🇷 France · 🇳🇱 Netherlands · 🇬🇧 UK · 🇯🇵 Japan · 🇨🇳 China · 🇰🇷 South Korea · 🇦🇺 Australia · 🇧🇷 Brazil · 🇨🇦 Canada · 🇮🇳 India · 🇷🇺 Russia · 🇵🇱 Poland · 🇨🇿 Czech Republic · 🇸🇪 Sweden · 🇩🇰 Denmark · 🇳🇴 Norway · 🇫🇮 Finland · 🇧🇪 Belgium · 🇮🇹 Italy · 🇨🇭 Switzerland · 🇦🇹 Austria · 🇪🇸 Spain · 🇵🇹 Portugal · 🇬🇷 Greece · 🇷🇴 Romania · 🇭🇺 Hungary · 🇧🇬 Bulgaria · 🇺🇦 Ukraine · 🇸🇰 Slovakia · 🇭🇷 Croatia · 🇸🇮 Slovenia · 🇮🇪 Ireland · 🇮🇸 Iceland · 🇮🇱 Israel · 🇿🇦 South Africa · 🇪🇬 Egypt · 🇸🇬 Singapore · 🇹🇭 Thailand · 🇻🇳 Vietnam · 🇮🇩 Indonesia · 🇲🇾 Malaysia · 🇵🇭 Philippines · 🇵🇰 Pakistan · 🇹🇼 Taiwan · 🇳🇿 New Zealand · 🇲🇽 Mexico · 🇦🇷 Argentina · 🇨🇱 Chile · 🇨🇴 Colombia

---

## 📁 Project Structure

```
Fastest-Linux-Mirror/
├── mirrorbench_gui.py          # Entry point
├── run.sh                      # Auto-setup + launch
├── pyproject.toml              # Project metadata
├── mirrorbench/
│   ├── core/
│   │   ├── models.py           # MirrorEntry, MirrorStatus
│   │   ├── tester.py           # HTTP speed probe + TCP latency
│   │   ├── runner.py           # ThreadPool concurrency manager
│   │   └── sorter.py           # Debounced live re-sort
│   ├── providers/              # One module per distro (14 total)
│   │   ├── ubuntu.py     ├── debian.py      ├── arch.py
│   │   ├── fedora.py     ├── opensuse.py    ├── mint.py
│   │   ├── rocky.py      ├── almalinux.py   ├── kali.py
│   │   ├── manjaro.py    ├── alpine.py      ├── centos.py
│   │   ├── voidlinux.py  └── pardus.py
│   └── gui/
│       ├── main_window.py      # Main PyQt6 window
│       ├── table_model.py      # QAbstractTableModel
│       ├── theme.py            # Dark stylesheet
│       └── clipboard.py        # Config snippet generator
├── scripts/mirrorbench.sh      # Bash/curl fallback (no Python)
└── build/                      # PyInstaller packaging
```

---

## 🔨 Adding a New Distro — Yeni Dağıtım Ekleme

1. Create `mirrorbench/providers/mydistro.py`:

```python
NAME = "My Distro"
RELEASES = ["v2", "v1"]
DEFAULT_RELEASE = "v2"
RELEASE_LABELS = {"v2": "v2 (Latest) ★", "v1": "v1"}
TEST_PATH = "path/to/small/file"

def get_test_path(release): return f"path/{release}/file"
def fetch_mirrors(release): ...  # return list[MirrorEntry]
```

2. Add `"mydistro"` to `_PROVIDERS` in `providers/__init__.py`
3. Add display name in `main_window.py` → `_populate_provider_combo()`
4. Add config snippet in `clipboard.py` → `build_snippet()`

---

## 🔒 Privacy — Gizlilik

**Fastest Linux Mirror does not collect any telemetry.**

The only network activity is:
- Fetching the official upstream mirror list for the selected distro
- HTTP range-download requests sent to each mirror for speed measurement

No data is sent to any third-party server. No analytics. No tracking. No cookies.

> **Gizlilik:** Hiçbir telemetri toplanmaz. Sadece seçtiğiniz dağıtımın yansı listesini çeker ve hız testi yapar. Üçüncü taraflara veri göndermez.

---

## 🤝 Contributing — Katkıda Bulunma

Pull requests are welcome! You can:

- Add a new distro provider
- Expand the fallback mirror list for existing distros
- Improve the UI or add new features
- Fix bugs or improve performance
- Add translations

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🔗 Related — İlgili Anahtar Kelimeler

**English:** linux mirror speed test · fastest linux mirror · mirror speed tester · test mirror speed · linux repository speed test · apt mirror speed · pacman mirror speed · dnf mirror speed · zypper mirror speed · best linux mirror · find fastest mirror · mirror benchmark tool · mirror latency test · ubuntu fastest mirror · debian fastest mirror · arch mirror speed test · fedora mirror speed test · linux mirror checker · download speed test linux mirror

**Türkçe:** linux yansı hız testi · en hızlı linux yansısı · linux mirror hız testi · ubuntu yansı hız testi · debian yansı testi · linux depo hız testi · apt mirror hız · pardus yansı hız testi · en hızlı mirror bulma · linux ayna hız testi · paket yöneticisi hız testi · linux repo hız testi aracı · yansı hız karşılaştırma · linux depo ayna test · en hızlı depo bulma

---

<p align="center">
  <b>⭐ Star this repo if it helped you find a faster mirror!</b><br>
  <i>Daha hızlı yansı bulmanıza yardımcı olduysa yıldız bırakın!</i>
</p>
