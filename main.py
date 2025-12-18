"""
OCR Pipeline - Main entry point for batch image text extraction.

Usage:
    python main.py                          # Use default config
    python main.py --config custom.yaml     # Use custom config
    python main.py --input data/raw --max-files 10
"""

import os
import sys
import argparse
import cv2
import json
from datetime import datetime, timezone

from src.utils.config_loader import load_config
from src.utils.logger import get_logger
from src.ingestion.file_scanner import scan_input_dir
from src.preprocessing.preprocess import preprocess_image
from src.ocr.tesseract_engine import run_tesseract, build_text
from src.postprocessing.db_writer import init_db, insert_document


def ensure_dirs(*dirs: str):
    """Create directories if they don't exist."""
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="OCR Pipeline - Extract text from images using Tesseract",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        default="config/config.yaml",
        help="Path to configuration file (default: config/config.yaml)",
    )
    parser.add_argument(
        "--input",
        help="Override input directory from config",
    )
    parser.add_argument(
        "--output",
        help="Override output directory from config",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        help="Override maximum files to process",
    )
    parser.add_argument(
        "--language",
        help="OCR language code (e.g., eng, fra, deu)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )
    return parser.parse_args()


def main():
    # Parse command line args
    args = parse_args()
    
    # Load config file
    try:
        cfg = load_config(args.config)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error loading config: {e}", file=sys.stderr)
        sys.exit(1)
    
    paths = cfg["paths"]

    # Override config with CLI arguments
    if args.input:
        paths["input_dir"] = args.input
    if args.output:
        paths["output_dir"] = args.output
    if args.max_files:
        cfg.setdefault("run", {})["max_files"] = args.max_files
    if args.language:
        cfg["ocr"]["language"] = args.language

    logger = get_logger(log_file=paths["log_file"])
    logger.info("Starting OCR Pipeline...")
    logger.info(f"Config: {args.config}")

    input_dir = paths["input_dir"]
    output_dir = paths["output_dir"]

    ensure_dirs(input_dir, output_dir, "logs")
    os.makedirs(os.path.join(output_dir, "json"), exist_ok=True)

    # ---------- DATABASE ----------
    db_path = cfg.get("database", {}).get("sqlite_path", "outputs/db/ocr_pipeline.db")
    conn = init_db(db_path)
    logger.info(f"SQLite DB initialized: {db_path}")

    try:
        # ---------- INGESTION ----------
        max_files = int(cfg.get("run", {}).get("max_files", 50))
        files, skipped = scan_input_dir(input_dir, max_files=max_files)

        logger.info(f"Found {len(files)} image(s) in {input_dir}")
        if skipped:
            logger.info(f"Skipped {len(skipped)} non-image file(s): {skipped[:5]}")

        if not files:
            logger.warning("No images found. Put images into data/raw and run again.")
            return
        
        # TODO: maybe add progress bar here? (tqdm library)

        # ---------- OCR PIPELINE LOOP ----------
        import time
        start_time = time.time()
        successful = 0
        failed = 0
        
        for idx, fp in enumerate(files, 1):
            logger.info(f"[{idx}/{len(files)}] Processing: {os.path.basename(fp)}")

            try:
                image = cv2.imread(fp)
                if image is None:
                    logger.warning(f"Could not read image: {fp}")
                    failed += 1
                    continue

                gray = preprocess_image(
                    image_bgr=image,
                    resize_max_width=int(cfg["preprocessing"]["resize_max_width"]),
                    denoise=bool(cfg["preprocessing"]["denoise"]),
                    thresholding=str(cfg["preprocessing"]["thresholding"]),
                )

                base = os.path.splitext(os.path.basename(fp))[0]
                cv2.imwrite(os.path.join(output_dir, f"{base}_preprocessed.png"), gray)

                ocr_data = run_tesseract(
                    gray,
                    lang=str(cfg["ocr"]["language"]),
                    psm=int(cfg["ocr"]["psm"]),
                    oem=int(cfg["ocr"]["oem"]),
                )

                result = build_text(
                    ocr_data,
                    min_conf=int(cfg["ocr"]["min_confidence"]),
                )

                doc = {
                    "metadata": {
                        "source_file": fp,
                        "processed_at": datetime.now(timezone.utc).isoformat(),
                    },
                    "ocr": result,
                }

                out_json = os.path.join(output_dir, "json", f"{base}.json")
                with open(out_json, "w", encoding="utf-8") as f:
                    json.dump(doc, f, ensure_ascii=False, indent=2)

                logger.info(f"Saved JSON: {out_json}")

                insert_document(conn, doc, out_json)
                successful += 1
                logger.info(f"✓ Completed: {os.path.basename(fp)}")
                
            except Exception as e:
                failed += 1
                logger.error(f"✗ Failed to process {os.path.basename(fp)}: {e}")
                continue

        # Summary
        elapsed_time = time.time() - start_time
        logger.info("\n" + "=" * 50)
        logger.info("Done!")
        logger.info(f"Processed: {successful}/{len(files)} files")
        if failed > 0:
            logger.info(f"Failed: {failed}")
        logger.info(f"Time: {elapsed_time:.1f}s (avg {elapsed_time/len(files):.1f}s per file)" if len(files) > 0 else f"Time: {elapsed_time:.1f}s")
        logger.info(f"Output: {output_dir}")
        logger.info("=" * 50)

    except KeyboardInterrupt:
        logger.warning("\n⚠️  Pipeline interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"❌ Pipeline failed: {e}", exc_info=args.verbose if 'args' in locals() else False)
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()


if __name__ == "__main__":
    main()
