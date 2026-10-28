# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅ |

Only the latest release receives fixes.

## Reporting a vulnerability

Do not open a public issue.

1. Use **Security → Report a vulnerability** on the
   [repository](https://github.com/AbuKaram01/KaramVT/security/advisories/new), or
2. email **abukaram01@proton.me**.

Include the version, operating system, reproduction steps and impact.

| Step | Target |
|------|--------|
| Acknowledgement | 7 days |
| Assessment and plan | 14 days |
| Coordinated disclosure | 90 days, sooner once a fix ships |

## Scope

**In scope:** the application (`src/karamvt`), the install and packaging
scripts (`scripts/`, `packaging/`) and the CI workflow.

**Out of scope:**

* Flaws in third-party components. Report them upstream (see
  [Notice/](Notice/)).
* Inaccurate or unwanted model output.
* Attacks that need an already-compromised account or machine.

## Security model

* **Local processing.** Transcription, translation and OCR run on the
  machine. Network code exists only for model downloads and OCR language
  data.
* **Fixed download sources.** Models come from a catalog compiled into the
  application, so user input cannot redirect a download. Redirects that
  leave HTTPS are refused. Files are written as `.part` and renamed once
  complete.
* **Prompt-injection defenses.** Subtitle and text input is wrapped in a
  random per-job delimiter. The prompt is fixed and not user-editable.
  Output is checked for wrong script, hijack-shaped replies and abnormal
  length, and falls back to the original text on a hit.
* **No shell strings.** External programs are started with argument
  lists, never through a shell command line.
* **Private user data.** On Linux, the translation history and saved
  interface state are created readable by the owner only. Writes are
  atomic, and damaged files are set aside instead of overwritten.
* **Per-user Windows install.** No administrator rights. The Tesseract
  download is pinned to a SHA-256; the GTK runtime is checked against the
  digest GitHub publishes for the release.
* **Dependency hygiene.** Dependabot updates the GitHub Actions weekly.

## Known limitations

* Model and OCR data are fetched over HTTPS from `main` branches with no
  checksum check. Integrity relies on TLS and the hosting provider.
* Prompt-injection defense is best effort. A small local model can still
  be steered. Treat translated output as untrusted text.
* Linux packages run `pip install` as root at install time, resolving
  unpinned dependencies from PyPI and compiling `llama-cpp-python`.
* Untrusted media and images are decoded by native libraries (FFmpeg via
  PyAV, Pillow, Tesseract). Keep them up to date.

## Disclosure

Reporters are credited in the release notes unless they ask otherwise.
Good-faith research that follows this policy is welcome.
