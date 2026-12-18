import argparse
import sys

from . import borders, cliopatria, conflicts, cshapes, metrics, sovereignty
from .validate import validate


def main() -> None:
    # Redirected Windows logs otherwise lose names outside the local code page.
    if sys.platform == "win32" and not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Build or validate Chronoglobe data")
    parser.add_argument("step", choices=(
        "borders", "cshapes", "cliopatria", "sovereignty", "metrics", "conflicts", "all", "validate",
    ))
    step = parser.parse_args().step
    if step in ("borders", "all"):
        borders.build()
    if step in ("cshapes", "all"):
        cshapes.build()
    if step in ("cliopatria", "all"):
        cliopatria.build()
    if step in ("sovereignty", "all"):
        sovereignty.build()
    if step in ("conflicts", "all"):
        conflicts.build()
    if step in ("metrics", "all"):
        metrics.build()
    if step in ("validate", "all"):
        validate()


if __name__ == "__main__":
    main()
