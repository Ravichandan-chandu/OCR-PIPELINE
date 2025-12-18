# Setup & Troubleshooting

## Quick Start Checklist

1. Install Python 3.8+
2. Install Tesseract OCR
3. Run: `pip install -r requirements.txt`
4. Put images in `data/raw/`
5. Run: `python main.py`

## Common Problems

**"python not found"**
- Install Python from python.org
- Or try `py` instead of `python`

**"ModuleNotFoundError"**
```bash
pip install -r requirements.txt
```

**"Tesseract not found"**
- Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
- Or set path: `$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"`

**"No images found"**
- Make sure images are in `data/raw/` folder
- Supported: .png, .jpg, .jpeg, .tif, .bmp

## Testing It Out

1. Check setup is correct:
```bash
python preflight_check.py
```

2. Test with one image:
```bash
python main.py --max-files 1
```

3. Check the output:
```bash
# Look at the JSON result
cat outputs/json/your_image.json

# Or query the database
sqlite3 outputs/db/ocr_pipeline.db "SELECT * FROM documents;"
```

## Notes

- Make sure to run from the project root directory
- Activate virtual environment if you created one
- Config file must be present in `config/config.yaml`
