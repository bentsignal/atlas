import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUTPUT = ROOT / "public" / "data"
ISO3 = re.compile("[A-Z]{3}")


def download(url: str, filename: str) -> Path:
    path = RAW / filename
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {url}")
        request = Request(url, headers={"User-Agent": "chronoglobe-pipeline/0.1"})
        with urlopen(request, timeout=60) as response:
            content = response.read()
        path.write_bytes(content)
    return path


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")
