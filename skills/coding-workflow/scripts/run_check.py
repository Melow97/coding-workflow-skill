"""Run one local check and emit a machine-readable exit and timing record."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns


def positive_seconds(raw):
    seconds = int(raw)
    if seconds < 1:
        raise argparse.ArgumentTypeError("timeout must be at least one second")
    return seconds


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True, help="Short name for the check")
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("--timeout", type=positive_seconds, default=120)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        parser.error("provide a check command after --")

    start = perf_counter_ns()
    exit_code = None
    try:
        completed = subprocess.run(
            command, cwd=args.cwd, timeout=args.timeout,
            stdin=subprocess.DEVNULL, stdout=sys.stderr, stderr=sys.stderr, check=False,
        )
        exit_code = completed.returncode
        status = "passed" if exit_code == 0 else "failed"
        wrapper_code = exit_code if 0 <= exit_code <= 255 else 1
    except subprocess.TimeoutExpired:
        status, wrapper_code = "timed_out", 124
        print(f"Check exceeded {args.timeout} seconds.", file=sys.stderr)
    except OSError as error:
        status, wrapper_code = "start_error", 127
        print(f"Could not start check: {error.strerror or type(error).__name__}", file=sys.stderr)

    print(json.dumps({
        "label": args.label,
        "status": status,
        "exit_code": exit_code,
        "elapsed_ms": round((perf_counter_ns() - start) / 1_000_000, 3),
    }))
    return wrapper_code


if __name__ == "__main__":
    raise SystemExit(main())
