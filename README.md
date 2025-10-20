![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

# TransferToDocx
Convert screenshots/images/PDFs to **LaTeX** via GPT, then export **Word (.docx)** with Pandoc.

## Quickstart
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# macOS:  brew install pandoc poppler
# Ubuntu: sudo apt-get install pandoc poppler-utils
echo "OPENAI_API_KEY=sk-xxxx" > .env
python app.py
