"""Update checksums without overwriting the recorded experimental environment."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
names = ["README.txt", "coverage.json", "environment.json", "requirements.txt",
         "verify_derivatives.py", "verify_archive.py", "prepare_archive.py",
         "verify_star.py", "star-results.json", "derivative-results.json", "derivative-plot.tex",
         "supplement-readme.txt", "LICENSE.cp2k"]
for directory in ("validation-20261018", "stationarity-20261019"):
    for path in (ROOT / directory).rglob("*"):
        relative = path.relative_to(ROOT)
        if not path.is_file() or "__pycache__" in relative.parts:
            continue
        names.append(str(relative))
checksums = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
             for name in sorted(set(names))}
(ROOT / "SHA256SUMS.json").write_text(json.dumps(checksums, indent=2) + "\n")
print(f"Recorded {len(checksums)} archive checksums.")
