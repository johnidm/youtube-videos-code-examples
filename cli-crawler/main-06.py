import argparse

parser = argparse.ArgumentParser(prog="crawler")
 
storage = parser.add_argument_group("storage", "where downloaded files go")
storage.add_argument("--bucket", default="docs", help="S3 bucket for storage")
 
network = parser.add_argument_group("network")
network.add_argument("--retries", type=int, default=3, help="max attempts per file")
 
output = parser.add_mutually_exclusive_group()
output.add_argument("-q", "--quiet", action="store_true", help="print errors only")
output.add_argument("-v", "--verbose", action="store_true", help="print debug messages")
 
args = parser.parse_args()
print(vars(args))