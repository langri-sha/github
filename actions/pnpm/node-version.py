#!/usr/bin/env python3
import json
import os
import re
import sys

OPEN_LOWER_BOUND = re.compile(r"^(>=?)\s*(\d+)(?:\.\d+){0,2}$")


def fail(message: str) -> None:
    print(f"::error::{message}")
    sys.exit(1)


def resolve_node_version(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        fail(f"Could not read {path}: {error}")

    if not isinstance(data, dict):
        fail(f"{path} must contain a JSON object")

    engines = data.get("engines")
    if not isinstance(engines, dict) or not isinstance(engines.get("node"), str):
        fail(f"{path} must declare engines.node as a non-empty string")

    value = engines["node"]
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F or ch in "\u0085\u2028\u2029" for ch in value):
        fail(f"{path} declares an invalid engines.node: {value!r}")

    raw = value.strip()
    if not raw:
        fail(f"{path} must declare engines.node as a non-empty string")

    match = OPEN_LOWER_BOUND.fullmatch(raw)
    if match:
        return f"{raw} < {int(match.group(2)) + 1}"
    return raw


def main(argv: list[str]) -> None:
    if len(argv) > 2:
        fail(f"Expected at most one argument (path to package.json), got {len(argv) - 1}")

    path = argv[1] if len(argv) == 2 else "package.json"
    if not path:
        fail("package.json path must not be empty")

    resolved = resolve_node_version(path)
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        print(f"Resolved Node.js version {resolved} from {path}")
        with open(output_path, "a", encoding="utf-8") as output:
            print(f"version={resolved}", file=output)
    else:
        print(resolved)


if __name__ == "__main__":
    main(sys.argv)
