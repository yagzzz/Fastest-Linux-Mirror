#!/usr/bin/env bash
# =============================================================================
# MirrorBench – Bash CLI mirror speed tester (curl-based fallback)
# =============================================================================
# Tests a list of mirrors using curl and prints a sorted table.
# No Python required for this script.
#
# Usage:
#   ./scripts/mirrorbench.sh [OPTIONS]
#
# Options:
#   -d, --distro <name>    Distro to test: ubuntu|debian|arch|fedora|opensuse|mint
#                          (default: ubuntu)
#   -r, --release <ver>    Release/version (default: noble for ubuntu, bookworm for debian)
#   -n, --count <n>        Number of top mirrors to display (default: 20)
#   -c, --concurrency <n>  Parallel tests (default: 8)
#   -o, --output <file>    Save results to CSV file
#   -h, --help             Show this help
#
# Example:
#   ./scripts/mirrorbench.sh -d ubuntu -r noble -n 15
# =============================================================================

set -euo pipefail

# ── defaults ─────────────────────────────────────────────────────────────────
DISTRO="ubuntu"
RELEASE=""
TOP_N=20
CONCURRENCY=8
OUTPUT_FILE=""
TIMEOUT=10
RANGE_BYTES=524288   # 512 KB

# ── colors ────────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; BOLD='\033[1m'; RESET='\033[0m'
NC='\033[0m'

# ── arg parsing ───────────────────────────────────────────────────────────────
while [[ $# -gt 0 ]]; do
    case "$1" in
        -d|--distro)    DISTRO="$2";      shift 2 ;;
        -r|--release)   RELEASE="$2";     shift 2 ;;
        -n|--count)     TOP_N="$2";       shift 2 ;;
        -c|--concurrency) CONCURRENCY="$2"; shift 2 ;;
        -o|--output)    OUTPUT_FILE="$2"; shift 2 ;;
        -h|--help)
            head -40 "$0" | grep '^#' | sed 's/^# \?//'
            exit 0
            ;;
        *) echo "Unknown option: $1" >&2; exit 1 ;;
    esac
done

# ── mirror lists ──────────────────────────────────────────────────────────────
declare -A DISTRO_MIRRORS

DISTRO_MIRRORS["ubuntu"]="
https://archive.ubuntu.com/ubuntu/
https://mirror.enzu.com/ubuntu/
https://mirrors.kernel.org/ubuntu/
https://mirror.us.leaseweb.net/ubuntu/
https://ftp.halifax.rwth-aachen.de/ubuntu/
https://mirror.selfnet.de/ubuntu/
https://ubuntu.mirror.lrz.de/ubuntu/
https://mirror.netcologne.de/ubuntu/
https://ftp.acc.umu.se/ubuntu/
https://mirror.nsc.liu.se/ubuntu/
https://ftp.belnet.be/ubuntu/
https://mirrors.dotsrc.org/ubuntu/
https://ubuntu.mirror.garr.it/ubuntu/
https://ftp.nluug.nl/ubuntu/
https://mirrors.aliyun.com/ubuntu/
https://mirrors.tuna.tsinghua.edu.cn/ubuntu/
https://mirrors.ustc.edu.cn/ubuntu/
https://ftp.jaist.ac.jp/pub/Linux/ubuntu/
https://mirror.aarnet.edu.au/pub/ubuntu/archive/
https://mirror.optus.net/ubuntu/
https://ubuntu.c3sl.ufpr.br/ubuntu/
https://mirror.ufscar.br/ubuntu/
https://mirror.init7.net/ubuntu/
https://mirrors.ocf.berkeley.edu/ubuntu/
"

DISTRO_MIRRORS["debian"]="
https://deb.debian.org/debian/
https://ftp.de.debian.org/debian/
https://ftp.fr.debian.org/debian/
https://ftp.uk.debian.org/debian/
https://ftp.us.debian.org/debian/
https://ftp.jp.debian.org/debian/
https://ftp.au.debian.org/debian/
https://ftp.br.debian.org/debian/
https://ftp.nl.debian.org/debian/
https://ftp.se.debian.org/debian/
https://mirrors.tuna.tsinghua.edu.cn/debian/
https://mirrors.aliyun.com/debian/
https://mirror.init7.net/debian/
https://mirrors.dotsrc.org/debian/
https://mirrors.kernel.org/debian/
https://ftp.nluug.nl/debian/
https://mirror.aarnet.edu.au/pub/debian/
"

DISTRO_MIRRORS["arch"]="
https://mirror.rackspace.com/archlinux/
https://mirrors.kernel.org/archlinux/
https://mirror.leaseweb.net/archlinux/
https://mirrors.dotsrc.org/archlinux/
https://ftp.acc.umu.se/mirror/archlinux/
https://mirror.netcologne.de/archlinux/
https://mirrors.aliyun.com/archlinux/
https://mirrors.tuna.tsinghua.edu.cn/archlinux/
https://ftp.jaist.ac.jp/pub/Linux/ArchLinux/
https://mirror.aarnet.edu.au/pub/archlinux/
https://mirror.init7.net/archlinux/
https://archlinux.mirror.garr.it/
"

DISTRO_MIRRORS["fedora"]="
https://mirror.math.princeton.edu/pub/fedora/linux/
https://mirrors.kernel.org/fedora/
https://fedora.mirror.lrz.de/linux/
https://ftp.fau.de/fedora/linux/
https://mirrors.dotsrc.org/fedora/linux/
https://ftp.acc.umu.se/mirror/fedora/linux/
https://ftp.nluug.nl/pub/os/Linux/distr/fedora/
https://mirrors.aliyun.com/fedora/
https://mirrors.tuna.tsinghua.edu.cn/fedora/
https://ftp.jaist.ac.jp/pub/Linux/Fedora/
https://mirror.aarnet.edu.au/pub/fedora/linux/
https://mirror.init7.net/fedora/linux/
"

DISTRO_MIRRORS["opensuse"]="
https://mirror.rackspace.com/opensuse/
https://mirrors.kernel.org/opensuse/
https://opensuse.mirror.lrz.de/
https://ftp.fau.de/opensuse/
https://mirrors.dotsrc.org/opensuse/
https://ftp.acc.umu.se/mirror/opensuse/
https://ftp.nluug.nl/pub/os/Linux/distr/opensuse/
https://ftp.belnet.be/mirror/ftp.opensuse.org/
https://mirrors.aliyun.com/opensuse/
https://mirrors.tuna.tsinghua.edu.cn/opensuse/
https://ftp.jaist.ac.jp/pub/Linux/openSUSE/
https://mirror.aarnet.edu.au/pub/opensuse/
https://mirror.init7.net/opensuse/
"

DISTRO_MIRRORS["mint"]="
https://mirrors.kernel.org/linuxmint/
https://linuxmint.mirror.lrz.de/
https://ftp.fau.de/mint/
https://mirrors.dotsrc.org/linuxmint/
https://ftp.acc.umu.se/mirror/linuxmint.com/
https://ftp.nluug.nl/os/Linux/distr/linuxmint/
https://mirrors.aliyun.com/linuxmint/
https://mirrors.tuna.tsinghua.edu.cn/linuxmint/
https://ftp.jaist.ac.jp/pub/Linux/LinuxMint/
https://mirror.aarnet.edu.au/pub/linuxmint/
https://linuxmint.c3sl.ufpr.br/
https://mirror.init7.net/linuxmint/
"

# ── test path per distro ──────────────────────────────────────────────────────
get_test_path() {
    local distro="$1" release="${2:-}"
    case "$distro" in
        ubuntu)   echo "dists/${release:-noble}/Release" ;;
        debian)   echo "dists/${release:-bookworm}/Release" ;;
        arch)     echo "core/os/x86_64/core.db" ;;
        fedora)   echo "releases/${release:-41}/Everything/x86_64/os/repodata/repomd.xml" ;;
        opensuse) echo "tumbleweed/repo/oss/repodata/repomd.xml" ;;
        mint)     echo "packages/pool/main/" ;;
        *)        echo "" ;;
    esac
}

# ── test a single mirror ───────────────────────────────────────────────────────
test_mirror() {
    local url="$1" test_path="$2"
    local full_url="${url%/}/${test_path#/}"

    # TCP latency via curl time_connect
    local connect_ms speed_mbps
    local result
    result=$(curl -s -o /dev/null \
        --max-time "$TIMEOUT" \
        --range "0-$((RANGE_BYTES - 1))" \
        --write-out "%{time_connect} %{speed_download} %{http_code}" \
        --user-agent "MirrorBench/1.0-bash" \
        "$full_url" 2>/dev/null) || { echo "$url 9999 0.00 ERR"; return; }

    local t_conn speed_dl http_code
    read -r t_conn speed_dl http_code <<< "$result"

    if [[ "$http_code" == "000" ]]; then
        echo "$url 9999 0.00 ERR"
        return
    fi

    # speed_download from curl is bytes/sec; convert to MB/s
    speed_mbps=$(awk "BEGIN { printf \"%.3f\", $speed_dl / 1048576 }")
    connect_ms=$(awk "BEGIN { printf \"%.1f\", $t_conn * 1000 }")

    echo "$url $connect_ms $speed_mbps OK"
}

export -f test_mirror
export TIMEOUT RANGE_BYTES

# ── main ──────────────────────────────────────────────────────────────────────
main() {
    # Validate distro
    if [[ -z "${DISTRO_MIRRORS[$DISTRO]+x}" ]]; then
        echo -e "${RED}Unknown distro: $DISTRO${RESET}" >&2
        echo "Available: ubuntu debian arch fedora opensuse mint" >&2
        exit 1
    fi

    TEST_PATH="$(get_test_path "$DISTRO" "$RELEASE")"

    echo -e "${BOLD}${CYAN}MirrorBench – Bash edition${RESET}"
    echo -e "Distro: ${YELLOW}${DISTRO}${RESET}  Release: ${YELLOW}${RELEASE:-default}${RESET}"
    echo -e "Test path: ${TEST_PATH}"
    echo ""

    # Build mirror list
    mapfile -t MIRRORS <<< "${DISTRO_MIRRORS[$DISTRO]}"
    # Remove blank entries
    MIRRORS=("${MIRRORS[@]/#  /}")
    MIRRORS=( $(printf '%s\n' "${MIRRORS[@]}" | grep -v '^$' | head -60) )

    local total="${#MIRRORS[@]}"
    echo -e "Testing ${YELLOW}${total}${RESET} mirrors with concurrency ${CONCURRENCY}…"
    echo ""

    # Create temp dir for results
    local tmpdir
    tmpdir=$(mktemp -d)
    trap 'rm -rf "$tmpdir"' EXIT

    # Run tests in parallel using GNU parallel or xargs
    local results_file="$tmpdir/results.txt"

    if command -v parallel &>/dev/null; then
        printf '%s\n' "${MIRRORS[@]}" | \
            parallel -j "$CONCURRENCY" test_mirror {} "$TEST_PATH" >> "$results_file"
    else
        printf '%s\n' "${MIRRORS[@]}" | \
            xargs -P "$CONCURRENCY" -I{} bash -c 'test_mirror "$@"' _ {} "$TEST_PATH" >> "$results_file"
    fi

    # Sort by speed descending (column 3)
    local sorted
    sorted=$(sort -k3 -rn "$results_file" 2>/dev/null)

    # Print table header
    printf "\n${BOLD}%-55s %10s %12s %6s${RESET}\n" "Mirror" "Latency" "Speed" "Status"
    printf '%0.s─' {1..90}
    echo ""

    local rank=0
    while IFS= read -r line; do
        [[ -z "$line" ]] && continue
        local url lat spd status
        read -r url lat spd status <<< "$line"
        rank=$((rank + 1))

        if [[ "$status" == "ERR" ]]; then
            printf "${RED}%-55s %10s %12s %6s${RESET}\n" \
                "${url:0:54}" "--" "Error" "✗"
        elif [[ "$rank" -le 10 ]]; then
            printf "${GREEN}%-55s %8sms %9s MB/s %6s${RESET}\n" \
                "${url:0:54}" "$lat" "$spd" "#${rank}"
        else
            printf "%-55s %8sms %9s MB/s %6s\n" \
                "${url:0:54}" "$lat" "$spd" "#${rank}"
        fi

        [[ "$rank" -ge "$TOP_N" ]] && break
    done <<< "$sorted"

    echo ""

    # Save CSV if requested
    if [[ -n "$OUTPUT_FILE" ]]; then
        echo "mirror,latency_ms,speed_mbps,status" > "$OUTPUT_FILE"
        while IFS= read -r line; do
            [[ -z "$line" ]] && continue
            local url lat spd status
            read -r url lat spd status <<< "$line"
            echo "\"$url\",$lat,$spd,$status" >> "$OUTPUT_FILE"
        done <<< "$sorted"
        echo -e "Results saved to: ${CYAN}${OUTPUT_FILE}${RESET}"
    fi

    echo -e "${BOLD}Best mirror:${RESET} $(echo "$sorted" | head -1 | awk '{print $1}')"
    echo ""
}

main "$@"
