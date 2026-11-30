import argparse
 
parser = argparse.ArgumentParser(
    prog="crawler",
    description="Download public documents listed in a spreadsheet.",
    epilog="Example: crawler items.xlsx --output data/",
    formatter_class=argparse.ArgumentDefaultsHelpFormatter,
)
parser.add_argument("input", help="path to the source spreadsheet")
parser.add_argument("-o", "--output", default="data", help="directory for downloaded files")
 
args = parser.parse_args()
print(args)