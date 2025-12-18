# Dev Log

## 2025-12-18
- Added CLI arguments so you don't have to edit config every time
- Fixed some bugs with error handling
- Made Tesseract path detection cross-platform
- Still need to add PDF support

## 2025-12-15
- Initial version working
- Basic pipeline: scan -> preprocess -> OCR -> save
- SQLite storage working well

## Ideas / Future
- Add multiprocessing for speed (right now processes one at a time)
- Web interface would be nice
- Better handling of multi-column documents
- Maybe add Docker support?

## Issues Found
- Sometimes fails on very large images (memory)
- Handwritten text doesn't work well (expected - Tesseract limitation)
- Need better tests
