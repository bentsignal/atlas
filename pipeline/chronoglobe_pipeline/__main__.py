import argparse

from . import borders, metrics
from .validate import validate


def main() -> None:
    parser = argparse.ArgumentParser(description="Build or validate Chronoglobe data")
    parser.add_argument("step", choices=("borders", "metrics", "all", "validate"))
    step = parser.parse_args().step
    if step in ("borders", "all"):
        borders.build()
    if step in ("metrics", "all"):
        metrics.build()
    if step in ("validate", "all"):
        validate()


if __name__ == "__main__":
    main()
