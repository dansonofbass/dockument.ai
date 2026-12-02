"""Private subprocess entry point; canonical output travels only to the parent worker."""

import sys
from pathlib import Path

from .parsing import parse

if __name__ == "__main__":
    path, identifier, filename, strategy = sys.argv[1:]
    try:
        result = parse(Path(path), identifier, filename, strategy)
        sys.stdout.write(result.model_dump_json())
    except (ValueError, RuntimeError) as exc:
        sys.stderr.write(str(exc))
        raise SystemExit(2) from exc
