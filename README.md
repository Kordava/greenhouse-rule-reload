# Greenhouse Rule Reload

A greenhouse operator reloads a synthetic temperature rule in a running simulator. An invalid version keeps the threshold at 23 °C, a valid version changes it to 25 °C, and reapplying that version leaves it unchanged.

[Run and verify the demo](#run-and-verify-the-demo).

## Run and verify the demo

Use CPython 3.12.x and a POSIX shell with `mktemp` and `diff`. Verified on Linux with CPython 3.12.3. In a Bash shell, start in the repository root.
The zipapp is installed as an executable in a temporary directory, and the
demo calls it from that directory.

```bash
set -euo pipefail
project=$(pwd)
demo_dir=$(mktemp -d)
trap 'rm -rf -- "$demo_dir"' EXIT
tool="$demo_dir/greenhouse-rule-reload"
python3.12 -B -m zipapp src -p '/usr/bin/env python3.12' -o "$tool"
cd "$demo_dir"
"$tool" < "$project/examples/commands.jsonl" | diff -u "$project/examples/expected.jsonl" -
cd "$project"
python3.12 -B -m unittest discover -s tests -v
```

The comparison prints nothing. At 24 °C the initial rule asks for cooling. After the valid reload, the same temperature leaves cooling off.

## Why the value is validated before replacement

Assigning a version and then checking its payload can consume that version while leaving the old threshold. The [simulator](src/__main__.py) replaces the version and threshold as one validated pair. The [tests](tests/test_cli.py) verify a corrected version after invalid input and an idempotent retry.
