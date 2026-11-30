import argparse
from pathlib import Path
 
 
def positive_int(value: str) -> int:
    number = int(value)  # a ValueError becomes "invalid positive_int value"
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1, got {number}")
    return number
 
 
def existing_file(value: str) -> Path:
    path = Path(value)
    if not path.is_file():
        raise argparse.ArgumentTypeError(f"file not found: {value}")
    return path
 
 
parser = argparse.ArgumentParser(prog="crawler")
parser.add_argument("--input", type=existing_file, required=True, help="source spreadsheet")
parser.add_argument("--retries", type=positive_int, default=3, help="max attempts per file")
 
args = parser.parse_args()
print(vars(args))