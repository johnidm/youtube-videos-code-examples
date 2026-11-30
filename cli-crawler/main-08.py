import argparse
 
# Shared options. add_help=False avoids a duplicate -h in every child.
common = argparse.ArgumentParser(add_help=False)
common.add_argument("--log-file", default="crawler.log", help="log file path")
common.add_argument("--bucket", required=True, help="S3 bucket for storage")
 
 
def command_download(args):
    print(f"download: into s3://{args.bucket}, {args.retries} retries, log={args.log_file}")
 
 
def command_sync(args):
    print(f"sync: s3://{args.bucket} -> {args.api_url}, log={args.log_file}")
 
 
parser = argparse.ArgumentParser(prog="crawler")
subparsers = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
 
download_cmd = subparsers.add_parser("download", parents=[common], help="download files")
download_cmd.add_argument("--retries", type=int, default=3, help="max attempts per file")
download_cmd.set_defaults(func=command_download)
 
sync_cmd = subparsers.add_parser("sync", parents=[common], help="push data to the API")
sync_cmd.add_argument("--api-url", required=True, help="API endpoint URL")
sync_cmd.set_defaults(func=command_sync)
 
args = parser.parse_args()
args.func(args)