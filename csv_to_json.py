import csv
import json
import sys
from pathlib import Path

def normalize_header(h: str) -> str:
    """Strip spaces and normalize casing for robust matching."""
    return (h or "").strip()

def parse_float(cell: str):
    try:
        return float(str(cell).strip())
    except Exception:
        return None

def main():
    # Allow: python csv_to_json.py [input_csv] [output_json]
    in_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("table1.csv")
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("pwl_table.json")

    if not in_path.exists():
        print(f"ERROR: CSV file not found: {in_path}")
        sys.exit(1)

    # Read CSV with manual header normalization (more reliable than DictReader alone)
    with in_path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        try:
            raw_headers = next(reader)
        except StopIteration:
            print("ERROR: CSV is empty.")
            sys.exit(1)

        headers = [normalize_header(h) for h in raw_headers]

        # Find the PWL column (exact match after stripping)
        try:
            pwl_idx = headers.index("PWL")
        except ValueError:
            # Sometimes "PWL" might have weird casing or BOM; try case-insensitive match.
            lowered = [h.lower() for h in headers]
            if "pwl" in lowered:
                pwl_idx = lowered.index("pwl")
            else:
                print(f"ERROR: Could not find 'PWL' header in CSV. Found headers: {headers}")
                sys.exit(1)

        # Any other columns that look like n=*
        n_cols = []
        for i, h in enumerate(headers):
            if i == pwl_idx:
                continue
            if h.startswith("n="):
                n_cols.append((i, h.split("=", 1)[1].strip()))  # (index, "3")
            else:
                # Ignore non n=* columns silently (so you can keep notes in CSV)
                pass

        if not n_cols:
            print("ERROR: No 'n=*' columns found. Expected headers like n=3, n=4, ...")
            print(f"Headers seen: {headers}")
            sys.exit(1)

        # Build the JSON structure
        out = {}  # { "3": { "q_to_p": { "Q": P, ... } }, ... }
        row_num = 1  # counting after header

        for row in reader:
            row_num += 1
            # Pad row if shorter than headers
            if len(row) < len(headers):
                row = row + [""] * (len(headers) - len(row))

            # PWL value
            pwl_cell = row[pwl_idx].strip()
            if pwl_cell == "":
                # skip empty PWL row
                continue
            try:
                pwl = int(float(pwl_cell))
            except Exception:
                print(f"WARNING: Skipping row {row_num}: invalid PWL '{pwl_cell}'")
                continue

            # For each n=* column, read Q and map Q->PWL
            for idx, n_val in n_cols:
                q_cell = row[idx].strip() if idx < len(row) else ""
                if q_cell == "":
                    # no data for this n in this row; skip
                    continue

                q = parse_float(q_cell)
                if q is None:
                    print(f"WARNING: Skipping row {row_num}, n={n_val}: non-numeric Q '{q_cell}'")
                    continue

                n_key = str(n_val)  # e.g. "3"
                out.setdefault(n_key, {"q_to_p": {}})
                # Format Q with 4 decimals as JSON string key
                q_key = f"{q:.4f}"
                out[n_key]["q_to_p"][q_key] = pwl

    # Optional: ensure zero (PWL=50) exists for each n (not strictly required if in CSV)
    for n_key, obj in out.items():
        if "0.0000" not in obj["q_to_p"]:
            # If zero is missing but we have PWL 50 elsewhere, infer; otherwise skip.
            # (Your table includes it, so this is just a safety net.)
            pass

    # Write JSON
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"✅ Written {out_path} with n columns: {[n for _, n in n_cols]}")

if __name__ == "__main__":
    main()
