"""Command-line interface for translating config language to YAML."""

import sys
import yaml
from src.parser import ConfigError, parse_config


def main() -> int:
    """Read config from stdin, translate to YAML, write to stdout."""
    input_text = sys.stdin.read()
    try:
        data = parse_config(input_text)
    except ConfigError as err:
        sys.stderr.write(f"Error: {err}\n")
        return 1

    output_yaml = yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
    )
    sys.stdout.write(output_yaml)
    return 0


if __name__ == "__main__":
    sys.exit(main())