import argparse
import logging
import os
import sys
from pathlib import Path
 
__version__ = "1.4.0"
 
 
def existing_file(value: str) -> Path:
    path = Path(value)
    if not path.is_file():
        raise argparse.ArgumentTypeError(f"file not found: {value}")
    return path
 
 
def command_download(args) -> int:
    logging.info("downloading items from %s into s3://%s", args.input, args.bucket)
    return 0
 
 
def command_sync(args) -> int:
    logging.info("syncing s3://%s to %s", args.bucket, args.api_url)
    return 0
 
 
def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--bucket", required=True, help="S3 bucket")
    common.add_argument("--reset-state", nargs="?", const="all", choices=["all", "downloads"],
                        help="clear state first (no value means 'all')")
    
    verbosity = common.add_mutually_exclusive_group()
    verbosity.add_argument("-v", "--verbose", action="store_true", help="debug output")
    verbosity.add_argument("-q", "--quiet", action="store_true", help="errors only")
 
    parser = argparse.ArgumentParser(
        prog="crawler",
        description="Download public documents and sync them to an API.",
        epilog="Arguments can also be read from a file: crawler @args.txt",
        fromfile_prefix_chars="@",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    
    subparsers = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
 
    download = subparsers.add_parser("download", parents=[common], help="download the listed files")
    download.add_argument("--input", type=existing_file, required=True, help="source spreadsheet")
    download.set_defaults(func=command_download, cmd_parser=download)
 
    sync = subparsers.add_parser("sync", parents=[common], help="push downloaded data to the API")
    sync.add_argument("--api-url", required=True, help="API endpoint URL")
    sync.add_argument("--api-key", default=os.environ.get("CRAWLER_API_KEY"),
                      help="API key (falls back to $CRAWLER_API_KEY)")
    sync.set_defaults(func=command_sync, cmd_parser=sync)
    return parser
 
 
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
 
    # A rule across arguments and the environment: argparse can't express it alone
    if args.command == "sync" and not args.api_key:
        args.cmd_parser.error("--api-key is required (or set CRAWLER_API_KEY)")
 
    level = logging.ERROR if args.quiet else logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level, format="%(levelname)s %(message)s")
    
    if args.reset_state:
        logging.info("resetting state: %s", args.reset_state)
    return args.func(args)
 
 
if __name__ == "__main__":
    sys.exit(main())