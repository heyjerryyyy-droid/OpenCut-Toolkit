# OpenCut Toolkit — starter prototype

Offline command-line utilities for video editors. This is an early prototype, not an AI model or a finished editing application. No usage or adoption statistics are claimed.

## Setup
Install Python 3.10 or later. Scene detection also requires FFmpeg on PATH. Caption tools use only Python's standard library.

## Commands
```sh
python opencut.py clean-srt sample.srt cleaned.srt
python opencut.py caption-markers sample.srt markers.csv
python opencut.py scenes footage.mp4 scenes.csv --threshold 0.35
python -m unittest -v
```
On Windows, use `py` in place of `python` if needed. Use a new output filename; originals are preserved. Scene detection is based on frame-change scores, not emotional understanding. The CSV is a generic planning format, not a native Premiere timeline. Subtitle text is preserved apart from surrounding whitespace and numbering.

## Possible future work
Beat analysis, a graphical interface, native timeline export, and contextual clip ranking. These are not implemented yet.
