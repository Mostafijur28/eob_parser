from pathlib import Path
import json
import traceback
import re

from pdf_reader import PDFReader
from detector import CarrierDetector

from carriers.healthpartners import HealthPartnersParser
from carriers.delta import DeltaParser
from carriers.dentaquest import DentaQuestParser

from validator import validate_claim


PARSERS = {
    "healthpartners": HealthPartnersParser(),
    "delta":          DeltaParser(),
    "dentaquest":     DentaQuestParser(),
}

# Carriers to dump raw text for
DEBUG_CARRIERS = {"delta", "dentaquest"}

DEBUG_DIR = Path("debug")


def dump_raw_text(pdf_path: Path, carrier: str, text: str):
    """
    Write three debug files per PDF:
      1. <stem>_raw.txt        — full extracted text (repr so whitespace is visible)
      2. <stem>_blocks.txt     — each split block numbered, first 800 chars
      3. <stem>_fields.txt     — every line that contains a keyword we care about
    """
    DEBUG_DIR.mkdir(exist_ok=True)
    stem = pdf_path.stem

    # 1. Full raw text with repr so \n, \t, spaces are all visible
    raw_file = DEBUG_DIR / f"{stem}_raw.txt"
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(repr(text))
    print(f"  [DEBUG] Raw text  -> {raw_file}")

    # 2. Blocks — split on the carrier's anchor and show each one numbered
    if carrier == "delta":
        anchor = r"Patient Name:"
    elif carrier == "dentaquest":
        anchor = r"\d{15}"   # show 800 chars around each 15-digit claim number
    else:
        anchor = r"PAT CTRL #:"

    blocks_file = DEBUG_DIR / f"{stem}_blocks.txt"
    with open(blocks_file, "w", encoding="utf-8") as f:
        if carrier == "dentaquest":
            # For DentaQuest show context windows around each claim number
            for i, m in enumerate(re.finditer(r"\d{15}", text)):
                start = max(0, m.start() - 100)
                end   = min(len(text), m.end() + 300)
                f.write(f"\n{'='*60}\n")
                f.write(f"CLAIM NUMBER CONTEXT #{i+1}: {m.group()}\n")
                f.write(f"{'='*60}\n")
                f.write(repr(text[start:end]))
                f.write("\n")
        else:
            blocks = re.split(anchor, text, flags=re.I)[1:]
            for i, block in enumerate(blocks):
                f.write(f"\n{'='*60}\n")
                f.write(f"BLOCK #{i+1}\n")
                f.write(f"{'='*60}\n")
                f.write(repr(block[:800]))
                f.write("\n")
    print(f"  [DEBUG] Blocks    -> {blocks_file}")

    # 3. Field lines — every line containing a keyword we care about
    keywords = [
        "patient", "subscriber", "claim", "member",
        "payment", "amount", "paid", "date", "procedure",
        "relationship", "corrected", "reversal", "interest",
        "adjustment", "check", "eft", "total"
    ]
    fields_file = DEBUG_DIR / f"{stem}_fields.txt"
    with open(fields_file, "w", encoding="utf-8") as f:
        for i, line in enumerate(text.splitlines()):
            lower = line.lower()
            if any(kw in lower for kw in keywords):
                f.write(f"L{i:04d}: {repr(line)}\n")
    print(f"  [DEBUG] Fields    -> {fields_file}")


def process_pdf(pdf_path: Path):

    print(f"\nProcessing: {pdf_path.name}")

    text = PDFReader.read(pdf_path)

    carrier = CarrierDetector.detect(text)
    print(f"  Detected carrier: {carrier}")

    # Dump raw text before parsing for debug carriers
    if carrier in DEBUG_CARRIERS:
        print(f"  [DEBUG] Dumping raw text for {carrier}...")
        dump_raw_text(pdf_path, carrier, text)

    parser = PARSERS[carrier]
    result = parser.parse(text)

    result["source_file"] = pdf_path.name
    result["carrier"]     = carrier

    if "claims" in result:
        for claim in result["claims"]:
            errors = validate_claim(claim)
            if errors:
                claim["validation_errors"] = errors

    # Extra debug: print first claim raw output for delta/dentaquest
    if carrier in DEBUG_CARRIERS and result.get("claims"):
        print(f"  [DEBUG] First claim parsed:")
        first = result["claims"][0]
        for k, v in first.items():
            if k != "service_lines":
                print(f"    {k}: {v!r}")
        if first.get("service_lines"):
            print(f"    service_lines[0]: {first['service_lines'][0]!r}")
        print(f"    total claims: {len(result['claims'])}")

    return result


def save_result(output_dir: Path, pdf_path: Path, result: dict):

    output_file = output_dir / f"{pdf_path.stem}.json"

    with open(output_file, "w", encoding="utf-8") as fp:
        json.dump(result, fp, indent=4, ensure_ascii=False)

    print(f"  Saved: {output_file}")


def main():

    root = Path("eobs")

    if not root.exists():
        raise FileNotFoundError("eobs directory not found")

    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    pdfs = list(root.rglob("*.pdf"))
    print(f"Found {len(pdfs)} PDF files")
    print(f"Debug output will be written to: {DEBUG_DIR.resolve()}\n")

    success = 0
    failed  = 0

    for pdf in pdfs:
        try:
            result = process_pdf(pdf)
            save_result(output_dir, pdf, result)
            success += 1

        except Exception as e:
            failed += 1
            print(f"\n  FAILED: {pdf.name}")
            print(f"  Error: {e}")
            traceback.print_exc()

            error_file = output_dir / f"{pdf.stem}_error.json"
            with open(error_file, "w") as fp:
                json.dump({"file": pdf.name, "error": str(e)}, fp, indent=4)

    print("\n" + "=" * 50)
    print(f"Completed.  Success={success}  Failed={failed}")
    print(f"Debug files written to: {DEBUG_DIR.resolve()}")


if __name__ == "__main__":
    main()