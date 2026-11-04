import argparse
 
parser = argparse.ArgumentParser(prog="crawler")
parser.add_argument("inputs", nargs="+", help="one or more spreadsheets")
parser.add_argument("--only", nargs="*", default=[], metavar="ID", help="restrict to these item ids")
parser.add_argument(
    "--reset-state",
    nargs="?",
    const="all",
    default=None,
    choices=["all", "downloads"],
    help="clear state before running (no value means 'all')",
)
 
args = parser.parse_args()
print(vars(args))