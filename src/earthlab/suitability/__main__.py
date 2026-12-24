"""Print a saved October–September field comparison as JSON."""

import argparse
import json
from pathlib import Path

from . import RULES, analyze, gaps

parser = argparse.ArgumentParser()
parser.add_argument("report", type=Path)
parser.add_argument("crops", nargs="*")
args = parser.parse_args()
record = json.loads(args.report.read_text())
selected = args.crops or [name for name, rule in RULES.items() if not gaps(rule)]
print(
    json.dumps(
        analyze(record, selected, record.get("irrigation_m3_ha")), default=str, indent=2
    )
)
