# KaramVT

*Karam Video Translator*

An offline desktop app that turns video into subtitles, translates them,
and translates text, including text read from images. Speech recognition,
translation and OCR all run on your computer.

## Why KaramVT?

* **Fully offline:** No cloud service, account or telemetry. The only
  network use is downloading models.
* **Whole courses at once:** Pick a folder; sub-folders are searched and
  the output can mirror its structure.
* **Resumable:** Progress is saved as a job runs. A stopped or crashed
  batch continues where it left off instead of starting over.
* **Contained translator:** The model only ever translates. The prompt is
  fixed, input is fenced off against prompt injection, and suspicious
  output falls back to the original text.
* **Safe writes:** Subtitle files are saved completely or not at all.

## What it does

**Video tab:** Give it a video or a folder and get a subtitle file
(`.srt` / `.vtt`) in the video's own language, or translated into one or
several languages at once. An existing `.srt` / `.vtt` file can be
translated too.

Subtitle input is cleaned before translation:

* Formatting tags (`<i>`, `<c>`, `<v Anna>`, `{\an8}`) are removed and
  entities such as `&amp;` are decoded.
* A two-line cue stays a two-line cue.
* The repeated lines of YouTube automatic captions (as downloaded by
  `yt-dlp`) are kept once.

**Text tab:** Translate pasted text, or extract it from an image (OCR)
and translate that. Finished translations are kept in a local history.

67 languages are supported for transcription, translation and OCR.

## Models

Downloaded from inside the app on first use, with resume.

| Role | Model | Size |
|------|-------|------|
| Speech | Whisper large-v3-turbo (recommended) | ≈ 1.6 GB |
| Speech | Whisper large-v3 | ≈ 3.1 GB |
| Translation | Gemma 4 E2B, Q4 / Q6 / Q8 | ≈ 3.2 / 4.7 / 5.3 GB |
| Translation | Gemma 4 E4B, Q4 / Q6 / Q8 | ≈ 5.1 / 7.5 / 8.7 GB |

OCR language data is fetched from Tesseract's official repositories at
three quality tiers: `fast`, `standard`, `best`.

## Installation

### Pre-built packages (recommended)

Download the latest release for your system from the
[Releases](https://github.com/AbuKaram01/KaramVT/releases) page.

**Debian / Ubuntu**
```sh
sudo apt install ./karamvt_0.1.0_amd64.deb
```

**Fedora / RHEL**
```sh
sudo dnf install ./karamvt-0.1.0-1.x86_64.rpm
```

**Arch Linux**
```sh
packaging/build-arch.sh && sudo pacman -U packaging/dist/karamvt-0.1.0-1-x86_64.pkg.tar.*
```

**Windows 10 / 11 (64-bit)**

Run `karamvt-0.1.0-windows-setup.exe`. It installs per user, needs no
administrator rights, and carries GTK 4, Tesseract and the Python
libraries.

> **Note:** Linux packages ship no Python libraries. On install, a private
> environment is created in `/opt/karamvt/venv` and the libraries are
> installed from PyPI. This needs internet access and a C++ toolchain
> (`llama-cpp-python` is compiled). If it fails, fix the cause and run
> `sudo /usr/lib/karamvt/setup-venv`.

For NVIDIA GPUs, install the `karamvt-cuda` variant of the same package.

### Install from source

```sh
git clone https://github.com/AbuKaram01/KaramVT.git
cd KaramVT
./scripts/install-debian.sh          # Debian / Ubuntu
./scripts/install-arch.sh [--cuda]   # Arch and derivatives
```

```powershell
scripts\install-windows.ps1          # Windows
```

Requires Python 3.10+, GTK 4 and libadwaita 1.5+ (Linux).

## Usage

```sh
karamvt-gui
```

1. **Download models:** the welcome guide on first launch, or
   *Preferences*.
2. **Video tab:** press **Choose File…** or **Choose Folder…**, set the
   options, then **Start**.
3. **Text tab:** paste text or import an image, choose languages,
   translate.

| Setting | Meaning |
|---------|---------|
| Source language | A specific language, or auto-detect |
| Target languages | One or several; none means transcribe only |
| Output format | `.srt` or `.vtt` |
| Output folder | Next to each input, or one folder mirroring the input tree |
| Processing device | `auto` (GPU only if CUDA is found), `cpu`, `gpu` |

**Start over** discards the saved progress of a job and runs it from scratch.

## Documentation

* [ARCHITECTURE.md](ARCHITECTURE.md): how the code is organised
* [SECURITY.md](SECURITY.md): security model and reporting
* [Notice/](Notice/): licenses of third-party components

## Built on

[faster-whisper](https://github.com/SYSTRAN/faster-whisper) ·
[llama-cpp-python](https://github.com/abetlen/llama-cpp-python) ·
[Tesseract](https://github.com/tesseract-ocr/tesseract) ·
[GTK 4](https://gtk.org) · [libadwaita](https://gnome.pages.gitlab.gnome.org/libadwaita/)

## License

AGPL-3.0-or-later — see [LICENSE](LICENSE).
