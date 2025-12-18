# Development Notes

## Recent Changes

- Added CLI arguments (can now override config via command line)
- Better error handling throughout
- Cross-platform Tesseract path detection
- Added tests folder (basic pytest setup)
- Cleaned up logging output
- Fixed config file duplicate sections

## Design Choices

**Why Tesseract?**
- Open source and well-maintained
- Good accuracy for printed text
- Already familiar with it

**Why SQLite?**
- Simple, no setup needed
- Good enough for this use case
- Easy to query results later

**Why this folder structure?**
- Separates different pipeline stages
- Makes it easy to modify one part without breaking others

## Known Issues / TODOs

- [ ] Add PDF support (would need pdf2image library)
- [ ] Performance could be better with multiprocessing
- [ ] Tests are basic, need more coverage
- [ ] Could use better progress indicators
- [ ] Maybe add a simple web interface?

## What I Learned

- Tesseract works really well on clean scans but struggles with handwriting
- Image preprocessing makes a huge difference in accuracy
- Otsu thresholding is surprisingly effective
- SQLite is perfect for this - no server setup needed

## Potential Improvements

1. **Speed**: Use multiprocessing to process multiple images at once
2. **Accuracy**: Try different preprocessing techniques based on image quality
3. **Usability**: Add a web UI or REST API
4. **Features**: Support PDFs, extract tables, handle multi-column layouts
