import argparse
 
parser = argparse.ArgumentParser(prog="crawler", description="Document crawler")
subparsers = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
 
download_cmd = subparsers.add_parser("download", help="download the listed files")
download_cmd.add_argument("--retries", type=int, default=3, help="max attempts per file")
 
sync_cmd = subparsers.add_parser("sync", help="push downloaded data to the API")
sync_cmd.add_argument("--api-url", required=True, help="API endpoint URL")
 
args = parser.parse_args()
print(vars(args))