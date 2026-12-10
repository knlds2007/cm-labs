"""Run the variant 2 configuration translator from the command line."""

import argparse
import sys
from pathlib import Path

from translator import translate


def main(argv: list[str] | None = None) -> int:
    """Read a UTF-8 source file and send YAML to standard output."""
    parser = argparse.ArgumentParser(
        description="Переводчик учебного конфигурационного языка в YAML"
    )
    parser.add_argument(
        "-i", "--input", type=Path, required=True, help="входной файл UTF-8"
    )
    args = parser.parse_args(argv)

    try:
        source = args.input.read_text(encoding="utf-8")
        output = translate(source)
    except (OSError, ValueError) as error:
        print(f"{args.input}: {error}", file=sys.stderr)
        return 1

    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
