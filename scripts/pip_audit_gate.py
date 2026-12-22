"""Fail when a pip-audit JSON report contains a vulnerability that has a fixed version.

Usage::

    pip-audit -r requirements.txt -f json -o pip-audit.json || true
    python scripts/pip_audit_gate.py pip-audit.json

Every vulnerability is printed. Only those with a fix available make the gate fail; the others
cannot be fixed by upgrading and are reported for visibility (Dependabot alerts track them too).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def fixable(report: dict[str, Any]) -> list[str]:
    """Print every vulnerability in ``report`` and return the ones that have a fix."""
    blocking: list[str] = []
    for dependency in report.get("dependencies", []):
        if "skip_reason" in dependency:
            print(f"SKIPPED  {dependency['name']}: {dependency['skip_reason']}")
            continue
        for vuln in dependency.get("vulns", []):
            fixes = vuln.get("fix_versions") or []
            line = f"{dependency['name']}=={dependency['version']}  {vuln['id']}"
            if fixes:
                print(f"FIXABLE  {line}  -> {', '.join(fixes)}")
                blocking.append(line)
            else:
                print(f"NO FIX   {line}")
    return blocking


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    report = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    blocking = fixable(report)
    if blocking:
        print(f"\n{len(blocking)} vulnerabilit(y/ies) with a fix available: upgrade them.")
        return 1
    print("\nNo vulnerabilities with an available fix.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
