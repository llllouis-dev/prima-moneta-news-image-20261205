"""Copy entry.png to the make.fun output directory.

Reads the ``entry.png`` image sitting next to this script, validates it
(PNG signature, IHDR chunk, exactly 1024x1024 pixels, at most 1 MiB),
and copies it into the directory given by the ``MAKEFUN_OUTPUT_DIR``
environment variable (default ``/output``) as ``entry.png``.

The written file is read back and its SHA-256 is compared against the
source bytes before the script reports success.
"""

import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576  # 1 MiB
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def main() -> int:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(script_dir, "entry.png")

    try:
        with open(src_path, "rb") as f:
            data = f.read()
    except OSError as exc:
        print(f"error: cannot read {src_path}: {exc}", file=sys.stderr)
        return 1

    if len(data) > MAX_BYTES:
        print(
            f"error: entry.png is {len(data)} bytes, exceeds "
            f"the {MAX_BYTES}-byte limit",
            file=sys.stderr,
        )
        return 1

    if not data.startswith(PNG_SIGNATURE):
        print("error: entry.png does not start with the PNG signature", file=sys.stderr)
        return 1

    if len(data) < 24 or data[12:16] != b"IHDR":
        print("error: entry.png has no valid PNG IHDR chunk", file=sys.stderr)
        return 1

    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        print(
            f"error: entry.png is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}",
            file=sys.stderr,
        )
        return 1

    source_sha256 = hashlib.sha256(data).hexdigest()

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_path = os.path.join(output_dir, "entry.png")

    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(data)
        with open(output_path, "rb") as f:
            written = f.read()
    except OSError as exc:
        print(f"error: cannot write {output_path}: {exc}", file=sys.stderr)
        return 1

    written_sha256 = hashlib.sha256(written).hexdigest()
    if written_sha256 != source_sha256:
        print(
            f"error: sha256 mismatch after writing {output_path}: "
            f"wrote {written_sha256}, expected {source_sha256}",
            file=sys.stderr,
        )
        return 1

    print(f"output: {output_path}")
    print(f"bytes: {len(data)}")
    print(f"sha256: {source_sha256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
