# Third-Party Notices

KaramVT is licensed under AGPL-3.0-or-later ([LICENSE](../LICENSE)).
It builds on the components below. Each license text in this folder is
the upstream file, unmodified.

- **Linux packages** download the Python libraries at install time.
- **The Windows installer** bundles them, together with GTK 4, Tesseract
  and the Visual C++ runtime.
- **Models** are downloaded by the application on first use and are not
  distributed with it.

## Direct dependencies

| Component | Version | License | Text | Role |
|-----------|---------|---------|------|------|
| faster-whisper | 1.2.1 | MIT | [faster-whisper.txt](faster-whisper.txt) | Speech recognition |
| PyAV (`av`) | 18.1.1 | BSD-3-Clause | [av.txt](av.txt) | Audio decoding |
| llama-cpp-python | 0.3.38 | MIT | [llama-cpp-python.txt](llama-cpp-python.txt) | Translation engine binding |
| langdetect | 1.0.9 | Apache-2.0 | [langdetect.txt](langdetect.txt), [NOTICE](langdetect-NOTICE.txt) | Language detection |
| pytesseract | 0.3.13 | Apache-2.0 | [pytesseract.txt](pytesseract.txt) | Tesseract wrapper |
| Pillow | 13.0.0 | MIT-CMU | [pillow.txt](pillow.txt) | Image loading |
| PyGObject | 3.58.2 | LGPL-2.1-or-later | [pygobject.txt](pygobject.txt) | GTK bindings |

## Transitive dependencies

| Component | Version | License | Text |
|-----------|---------|---------|------|
| CTranslate2 | 4.9.5 | MIT | [ctranslate2.txt](ctranslate2.txt) |
| ONNX Runtime | 1.32.0 | MIT | [onnxruntime.txt](onnxruntime.txt) |
| tokenizers | 0.23.3 | Apache-2.0 | [tokenizers.txt](tokenizers.txt) |
| huggingface_hub | 2.8.0 | Apache-2.0 | [huggingface-hub.txt](huggingface-hub.txt) |
| hf-xet | 1.8.2 | Apache-2.0 | [hf-xet.txt](hf-xet.txt) |
| PyYAML | 6.0.5 | MIT | [pyyaml.txt](pyyaml.txt) |
| NumPy | 2.5.5 | BSD-3-Clause and others | [numpy.txt](numpy.txt) |
| protobuf | 7.37.1 | BSD-3-Clause | [protobuf.txt](protobuf.txt) |
| FlatBuffers | 26.12.11 | Apache-2.0 | [flatbuffers.txt](flatbuffers.txt) |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | [Apache](packaging-Apache-2.0.txt), [BSD](packaging-BSD-2-Clause.txt) |
| tqdm | 4.70.2 | MPL-2.0 AND MIT | [tqdm.txt](tqdm.txt) |
| typing_extensions | 4.16.0 | PSF-2.0 | [typing-extensions.txt](typing-extensions.txt) |
| fsspec | 2026.9.0 | BSD-3-Clause | [fsspec.txt](fsspec.txt) |
| filelock | 4.7.0 | MIT | [filelock.txt](filelock.txt) |
| click | 8.5.1 | BSD-3-Clause | [click.txt](click.txt) |
| httpx2 | 2.18.2 | BSD-3-Clause | [httpx2.txt](httpx2.txt) |
| httpcore2 | 2.18.2 | BSD-3-Clause | [httpcore2.txt](httpcore2.txt) |
| h11 | 0.16.0 | MIT | [h11.txt](h11.txt) |
| idna | 3.22 | BSD-3-Clause | [idna.txt](idna.txt) |
| anyio | 4.16.0 | MIT | [anyio.txt](anyio.txt) |
| truststore | 0.10.5 | MIT | [truststore.txt](truststore.txt) |
| six | 1.17.0 | MIT | [six.txt](six.txt) |
| diskcache | 5.6.4 | Apache-2.0 | [diskcache.txt](diskcache.txt) |
| Jinja2 | 3.1.6 | BSD-3-Clause | [jinja2.txt](jinja2.txt) |
| MarkupSafe | 3.0.4 | BSD-3-Clause | [markupsafe.txt](markupsafe.txt) |

Versions are those resolved on 2026-12-25; the project does not pin them.

## Native and system components

| Component | License | Text | Role |
|-----------|---------|------|------|
| llama.cpp | MIT | [llama.cpp.txt](llama.cpp.txt) | Inference engine, compiled into llama-cpp-python |
| FFmpeg | LGPL-3.0-or-later | [ffmpeg-LGPL-3.0.txt](ffmpeg-LGPL-3.0.txt) | Bundled in the PyAV wheel |
| GTK 4 | LGPL-2.0-or-later | [gtk.txt](gtk.txt) | Interface toolkit |
| libadwaita | LGPL-2.1-or-later | [libadwaita.txt](libadwaita.txt) | Interface components |
| Tesseract OCR | Apache-2.0 | [tesseract.txt](tesseract.txt) | OCR engine |
| Python | PSF-2.0 | [python.txt](python.txt) | Interpreter |
| Visual C++ Runtime | Microsoft redistributable terms | — | Windows installer only |

GTK 4 and libadwaita come from the system on Linux and from a pinned
[gvsbuild](https://github.com/wingtk/gvsbuild) release on Windows. The
Windows installer carries a portable Tesseract 5.4.0 build from
UB Mannheim.

## Models and data (downloaded at runtime)

| Component | License | Source |
|-----------|---------|--------|
| Whisper large-v3, large-v3-turbo | MIT ([whisper.txt](whisper.txt)) | `Systran/faster-whisper-large-v3`, `mobiuslabsgmbh/faster-whisper-large-v3-turbo` |
| Gemma 4 (E2B, E4B), GGUF | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | `unsloth/gemma-4-*-it-GGUF` |
| Tesseract language data | Apache-2.0 ([tesseract.txt](tesseract.txt)) | `tesseract-ocr/tessdata`, `tessdata_fast`, `tessdata_best` |

## Notes

- Binary wheels can carry further native libraries. ONNX Runtime ships
  its own `ThirdPartyNotices.txt`; Pillow's license file includes the
  notices of its bundled libraries.
- Development tools (pytest, ruff) are not distributed and are not listed.
