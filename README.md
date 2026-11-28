# Fastest Linux Mirror · MirrorBench

Compare package mirrors from your own connection. MirrorBench measures TCP latency and downloads a bounded amount of repository metadata, then ranks mirrors by observed throughput. It can generate package-manager configuration for a selected mirror.

![MirrorBench desktop window showing measured Debian mirrors](docs/screenshots/benchmark.png)

The screenshot shows a single run against a small set of Debian mirrors. Rankings depend on your network, mirror load and the size of the metadata returned.

## Install

Use Python 3.10 or later with PyQt6 available for your platform. Download the Python wheel from the [v1.1.0 release](https://github.com/yagzzz/Fastest-Linux-Mirror/releases/tag/v1.1.0), then run:

```sh
python -m pip install ./mirrorbench-1.1.0-py3-none-any.whl
python -m mirrorbench
```

To run from a source checkout:

```sh
git clone https://github.com/yagzzz/Fastest-Linux-Mirror.git
cd Fastest-Linux-Mirror
python -m pip install .
python -m mirrorbench
```

On Linux, `./run.sh` can create a virtual environment and start the application. Debian-based desktop environments may also need the `libxcb-cursor0` system package.

## Run a benchmark

1. Choose a distribution and release.
2. Select **Start Test**. Results appear as mirror checks finish.
3. Select a measured mirror and choose **Apply** to see the suggested configuration.
4. Review the snippet before copying it into your package-manager configuration.

Distribution providers include Debian, Ubuntu, Linux Mint, Arch, Manjaro, Fedora, openSUSE, CentOS Stream, Rocky Linux, AlmaLinux, Kali, Alpine, Void Linux and Pardus.

## How measurements work

- **Latency** measures the time to establish a TCP connection to the mirror.
- **Throughput** measures up to 512 KiB of distribution metadata and reports the result in MiB/s.
- **HTTPS** uses certificate verification. Connection, certificate and HTTP failures appear in the result table.
- **Cancellation** stops queued work and lets running operations finish or reach their timeouts.
- **Configuration** is shown as a snippet for review. Apply opens a dialog without writing system files.

## Share a benchmark result

Try one distribution and release on your own network. If a mirror fails or returns a surprising result, repeat the test once and compare the displayed values. Use the [benchmark feedback form](https://github.com/yagzzz/Fastest-Linux-Mirror/issues/new?template=benchmark-feedback.yml) to share the app version, distribution, public mirror hostname and displayed result.

## Develop and test

```sh
python -m unittest discover -s tests -v
```

The Qt interface is in `mirrorbench/gui/`, the benchmark engine is in `mirrorbench/core/`, and distribution definitions are in `mirrorbench/providers/`. When filing a mirror issue, include the distribution, release, mirror URL and displayed result.

The application contacts mirror directories and benchmark targets. [MIT License](LICENSE)
