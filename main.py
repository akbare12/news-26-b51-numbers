"""news-26-b51-numbers: copy the pre-rendered entry.png to the output dir.

The grader runs with the standard library only, so this file imports
nothing beyond os, shutil, sys and hashlib. The image itself is rendered
at build time by gen.py (Pillow) and committed to the repository as
entry.png; this script only copies that committed file to
MAKEFUN_OUTPUT_DIR/entry.png and verifies the copy byte for byte.
"""

import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "a74cf12d4205f3287469f19ce94db287279b057b311566ab08813793f8673957"
EXPECTED_SIZE = 197297
SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1024 * 1024  # competition cap: entry must stay under 1 MiB


def _repo_dir():
    here = os.path.abspath(__file__)
    return os.path.dirname(here)


def _sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _verify_copy(source, target):
    problems = []
    if not os.path.isfile(target):
        problems.append("output file missing: %s" % target)
        return problems
    size = os.path.getsize(target)
    if size != EXPECTED_SIZE:
        problems.append("size mismatch: got %d, expected %d" % (size, EXPECTED_SIZE))
    if size > MAX_BYTES:
        problems.append("output over 1 MiB: %d bytes" % size)
    digest = _sha256_of(target)
    if digest != EXPECTED_SHA256:
        problems.append("sha256 mismatch: got %s" % digest)
    source_digest = _sha256_of(source)
    if source_digest != EXPECTED_SHA256:
        problems.append("source sha256 mismatch: got %s" % source_digest)
    return problems


def _output_dir():
    wanted = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    if not wanted:
        wanted = "out"
    return wanted


def _main(argv):
    repo = _repo_dir()
    source = os.path.join(repo, SOURCE_NAME)
    if not os.path.isfile(source):
        print("error: %s not found in %s" % (SOURCE_NAME, repo), file=sys.stderr)
        return 1
    out_dir = _output_dir()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print("error: cannot create output dir %s: %s" % (out_dir, exc),
              file=sys.stderr)
        return 1
    target = os.path.join(out_dir, OUTPUT_NAME)
    try:
        shutil.copyfile(source, target)
    except OSError as exc:
        print("error: copy failed: %s" % exc, file=sys.stderr)
        return 1
    problems = _verify_copy(source, target)
    if problems:
        for item in problems:
            print("error: %s" % item, file=sys.stderr)
        return 1
    print("copied %s -> %s (%d bytes, sha256 %s)"
          % (source, target, EXPECTED_SIZE, EXPECTED_SHA256))
    print("verified: size and sha256 match the committed entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
