import argparse
 
parser = argparse.ArgumentParser(prog="crawler", formatter_class=argparse.ArgumentDefaultsHelpFormatter)
parser.add_argument("--bucket", required=True, metavar="NAME", help="S3 bucket for storage")
parser.add_argument("--retries", type=int, default=3, help="max attempts per file")
parser.add_argument("--log-name", dest="log_file", default="crawler.log", help="log file path")
parser.add_argument("--format", choices=["json", "csv"], default="json", help="output format")
 
args = parser.parse_args()
print(vars(args))
