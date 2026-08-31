# MarkItDown GUI

A small local desktop app that wraps Microsoft's [markitdown](https://github.com/microsoft/markitdown)
library to convert documents (PDF, Word, PowerPoint, Excel, images, audio,
HTML, ZIP, EPUB, and more) into Markdown, with a simple point-and-click GUI.

Runs entirely on your PC — nothing is uploaded anywhere.

## Requirements

- Python 3.10+
- Tkinter (included with most Python installs; on Linux you may need
  `sudo apt install python3-tk`)

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python markitdown_gui.py
```

1. Click **Add Files...** or **Add Folder...** to pick documents to convert.
2. Choose an **Output folder** (defaults to `~/markitdown_output`).
3. Click **Convert to Markdown**.
4. Converted `.md` files appear in the output folder; progress and any
   errors are shown in the log panel.

## Notes

- Conversion runs in a background thread so the GUI stays responsive.
- If a file of the same output name already exists, a numeric suffix is
  added instead of overwriting it.
- Some file types (e.g. audio transcription, certain image OCR) may need
  extra optional dependencies bundled by `markitdown[all]` in
  `requirements.txt`.
