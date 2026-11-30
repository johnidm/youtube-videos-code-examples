import argparse
 
parser = argparse.ArgumentParser(prog="crawler")
parser.add_argument("--dry-run", action="store_true", help="show what would be done")
parser.add_argument("--no-verify", dest="verify", action="store_false", help="skip TLS verification")
parser.add_argument("-v", "--verbose", action="count", default=0, help="more output (-vv for debug)")
parser.add_argument("--header", action="append", default=[], help="extra HTTP header (repeatable)")
parser.add_argument("--version", action="version", version="%(prog)s 1.4.0")
 
args = parser.parse_args()
print(vars(args))
