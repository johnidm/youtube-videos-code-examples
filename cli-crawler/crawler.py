# from main import main
 
# print("exit code:", main(["download", "--input", "items.xlsx", "--bucket", "docs", "-q"]))

from main import main
 
try:
    main(["download"])
except SystemExit as exc:
    print("SystemExit code:", exc.code)