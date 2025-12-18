# OCR Pipeline

A Python-based OCR pipeline that extracts text from images using Tesseract. Built this to automate document digitization for my college project / personal use.

## What it does

- Processes batches of images (PNG, JPG, etc.)
- Cleans up images before OCR (grayscale, denoising, thresholding)
- Extracts text with Tesseract OCR
- Saves results as JSON + SQLite database
- Filters out low-confidence words to reduce garbage output

## How it works

The pipeline processes images in 4 stages:
1. **File scanning** - Finds all images in the input folder
2. **Preprocessing** - Resizes, converts to grayscale, removes noise, applies thresholding
3. **OCR** - Runs Tesseract to extract text + confidence scores
4. **Storage** - Saves to JSON and SQLite database

## Installation

### Requirements
- Python 3.8 or higher
- Tesseract OCR installed on your system

**Install Tesseract:**
- Windows: Download from [here](https://github.com/UB-Mannheim/tesseract/wiki)
- Mac: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

### Setup
```bash
# Clone the repo
git clone <your-repo-url>
cd OCR-PIPELINE

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

## Configuration

You can tweak settings in `config/config.yaml`:

```yaml
preprocessing:
  resize_max_width: 1600    # Resize large images
  denoise: true             # Remove noise
  thresholding: "otsu"      # "otsu" or "adaptive"

ocr:
  language: "eng"           # Change for other languages
  min_confidence: 40        # Ignore words below this score

run:
  max_files: 50            # Limit number of files to process
```

## Usage

### Running the pipeline

```bash
# Put your images in data/raw/ folder, then:
python main.py

# Or with options:
python main.py --max-files 10
python main.py --input path/to/images --language fra
python main.py --help  # See all options
```

### Output

Results are saved in the `outputs/` folder:
- `{filename}_preprocessed.png` - The cleaned image
- `json/{filename}.json` - OCR results with word positions and confidence scores
- `db/ocr_pipeline.db` - SQLite database with all extracted text

Example JSON output:
```json
{
  "metadata": {
    "source_file": "data/raw/invoice.png",
    "processed_at": "2025-12-18T10:30:00Z"
  },
  "ocr": {
    "filtered_text": "Invoice Number INV-2025-001",
    "tokens": [...]  // Word-level data with bounding boxes
  }
}
```

## Project Structure

```
OCR-PIPELINE/
├── config/config.yaml       # Settings
├── data/raw/                # Put images here
├── outputs/                 # Results go here
├── src/
│   ├── ingestion/          # File scanning
│   ├── preprocessing/      # Image cleanup
│   ├── ocr/               # Tesseract wrapper
│   ├── postprocessing/    # DB storage
│   └── utils/             # Config & logging
├── main.py                # Main script
└── requirements.txt
```

## Notes

- Works best on documents with clear text (scans, screenshots, etc.)
- Blurry or low-quality images will have lower accuracy
- Processing time: ~2-5 seconds per image depending on size
- Supports PNG, JPG, JPEG, TIF, BMP formats

## Common Issues

**Tesseract not found error:**
- Make sure Tesseract is installed
- On Windows, you might need to set the path manually in `src/ocr/tesseract_engine.py`

**Low accuracy:**
- Try changing `thresholding: "adaptive"` in config for images with uneven lighting
- Make sure images are clear and high resolution

**No images found:**
- Check that images are actually in `data/raw/` folder
- Verify file extensions are supported

## TODO / Future Ideas

- Add PDF support (using pdf2image)
- Batch processing with multiprocessing for speed
- Maybe add a simple web UI?
- Support for table extraction
- ~~Add confidence filtering~~ ✓ Done

## License

MIT

## Credits

Built using Tesseract OCR and OpenCV. Thanks to the open source community!