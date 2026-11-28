# Fastest Linux Mirror

Fastest Linux Mirror (MirrorBench) is a desktop tool for comparing Linux package mirrors from your connection. It measures TCP connection latency and downloads up to 512 KiB of repository metadata from each mirror. Results are ranked by measured throughput in MiB/s.

## Install and run

Use Python 3.10 or newer with a PyQt6 wheel for your platform.

```sh
git clone https://github.com/yagzzz/Fastest-Linux-Mirror.git
cd Fastest-Linux-Mirror
python -m pip install .
python -m mirrorbench
```

On Linux, `./run.sh` also creates a virtual environment and launches the application. Debian-based desktop systems may need the `libxcb-cursor0` package.

## Benchmark a mirror

1. Choose a distribution and release.
2. Select **Start Test** and wait for the ranking to settle.
3. Select a mirror and use **Apply** to review and copy the package manager configuration. The application leaves your system configuration untouched.

A benchmark uses the actual repository metadata served by the mirror. Very small metadata files and simultaneous network activity can affect rankings. HTTPS mirrors with invalid certificates are reported as errors. Some providers use a bundled mirror list if their upstream directory is unavailable. Benchmarking requires a network connection.

Supported distributions include Ubuntu, Debian, Linux Mint, Arch, Manjaro, Fedora, openSUSE, CentOS Stream, Rocky Linux, AlmaLinux, Kali, Alpine, Void Linux and Pardus.

## Development

Run `python -m unittest discover -s tests -v` from the checkout. For a mirror issue, include the distribution, release, mirror URL and displayed error.

The app contacts upstream mirror directories and the mirrors it benchmarks. It includes no analytics or telemetry.

[MIT License](LICENSE)
