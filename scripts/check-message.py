import re
import runpy
import sys
from pathlib import Path

rules = runpy.run_path(str(Path(__file__).with_name("attribution-rite.py")))
message = Path(sys.argv[1]).read_text(errors="replace")
extra = re.compile(
    rules["START"] + rf"(?:co-?authored-by\s*:|generated with\b|(?:author|signed-off-by|assisted-by|generated-by):\s*{rules['TOOLS']})",
    re.IGNORECASE | re.MULTILINE,
)
if rules["SIGNATURE"].search(message) or extra.search(message):
    sys.exit("Commit rejected: remove AI attribution and Co-Authored-By trailers.")
