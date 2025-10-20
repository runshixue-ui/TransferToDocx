import os
import re
import glob
import base64
import subprocess
from datetime import datetime

from PIL import Image  # used by pdf2image output
import pyautogui
from pdf2image import convert_from_path
from openai import OpenAI

# =========== ✅ User Configuration ===========
# Read API key from environment variable (DO NOT hardcode secrets)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Missing OPENAI_API_KEY environment variable.")

# Input mode (choose exactly one)
USE_PDF = False
USE_IMAGE = True
USE_SCREENSHOT = False

# Paths (can be overridden via environment variables)
PDF_PATH = os.getenv("PDF_PATH", "examples/sample.pdf")
# If you want to process a folder of images, set IMAGE_PATH to that folder
IMAGE_PATH = os.getenv("IMAGE_PATH", "examples/sample_images")  # file or folder

# Output directory: defaults to Desktop but can be overridden
OUTPUT_DIR = os.getenv("OUTPUT_DIR", os.path.join(os.path.expanduser("~"), "Desktop"))

# Timestamped base name for output files
OUTPUT_BASE = f"latex_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

# =========== 📤 GPT Vision to LaTeX ===========
def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

client = OpenAI(api_key=OPENAI_API_KEY)

def gpt_image_to_latex(image_path: str) -> str:
    print(f"📤 Sending to GPT-4o: {image_path}")
    base64_img = encode_image(image_path)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Convert all content in this image into a complete LaTeX document (including a documentclass and equation blocks)."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            # Keeping PNG mime for simplicity; works for JPGs as well
                            "url": f"data:image/png;base64,{base64_img}"
                        }
                    }
                ]
            }
        ]
    )
    result = response.choices[0].message.content
    print("✅ LaTeX received from GPT")
    return result

# =========== 📄 PDF → Images ===========
def convert_pdf_to_images(pdf_path: str):
    images = convert_from_path(pdf_path, dpi=300)
    image_paths = []
    for i, img in enumerate(images):
        img_path = os.path.join(OUTPUT_DIR, f"{OUTPUT_BASE}_page{i+1}.png")
        img.save(img_path)
        image_paths.append(img_path)
    print(f"✅ Converted PDF to {len(image_paths)} image(s)")
    return image_paths

# =========== 🖼️ Screenshot ===========
def take_screenshot():
    shot_path = os.path.join(OUTPUT_DIR, f"{OUTPUT_BASE}_screenshot.png")
    screenshot = pyautogui.screenshot()
    screenshot.save(shot_path)
    print(f"✅ Screenshot saved: {shot_path}")
    return [shot_path]

# =========== 🔢 Natural Sort Helper ===========
def natural_key(path: str):
    """Sort by embedded numbers: 1.png, 2.png, ..., 14.png"""
    name = os.path.basename(path)
    m = re.search(r"(\d+)", name)
    return (0, int(m.group(1))) if m else (1, name.lower())

# =========== 🏁 Main ===========
def main():
    if USE_PDF:
        image_paths = convert_pdf_to_images(PDF_PATH)

    elif USE_SCREENSHOT:
        image_paths = take_screenshot()

    elif USE_IMAGE:
        if os.path.isdir(IMAGE_PATH):
            # Collect png/jpg/jpeg; add more suffixes if needed
            image_paths = []
            for pattern in ("*.png", "*.jpg", "*.jpeg"):
                image_paths.extend(glob.glob(os.path.join(IMAGE_PATH, pattern)))
            image_paths.sort(key=natural_key)

            if not image_paths:
                print("❌ No PNG/JPG/JPEG images found in the folder.")
                return
            print(f"🔎 Found {len(image_paths)} image(s); processing in numeric order.")
        else:
            image_paths = [IMAGE_PATH]
    else:
        print("❌ Error: no input mode enabled.")
        return

    for i, img_path in enumerate(image_paths):
        latex = gpt_image_to_latex(img_path)

        tex_path = os.path.join(OUTPUT_DIR, f"{OUTPUT_BASE}_p{i+1}.tex")
        docx_path = os.path.join(OUTPUT_DIR, f"{OUTPUT_BASE}_p{i+1}.docx")

        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(latex)
        print(f"📄 LaTeX saved: {tex_path}")

        # Requires pandoc to be installed and available on PATH
        subprocess.run(["pandoc", tex_path, "-o", docx_path], check=False)
        print(f"🎉 Word generated: {docx_path}")

if __name__ == "__main__":
    main()
