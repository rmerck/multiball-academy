# Checks that the committed art is what tools/art/SHA256SUMS records: every file listed has that hash,
# and every PNG under assets/ is listed. Needs nothing but Python (ctest art_sums).
#   python3 tools/art/check_sums.py [repo_root]
# After regenerating into a scratch root, the same file tells whether this platform draws the same bytes:
#   python3 tools/art/check_sums.py --make-all <scratch_root>
# --make-all checks only what make_all.py writes: Table A's files (assets/table_a, written by
# tools/art/table_a/ship.py from its masters) are left out.
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE_A = "assets/table_a/"


def main(root, make_all_only=False):
    listed = {}
    with open(os.path.join(HERE, "SHA256SUMS")) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            digest, name = line.rstrip("\n").split("  ", 1)
            if make_all_only and name.startswith(TABLE_A):
                continue
            listed[name] = digest
    problems = []
    for name, digest in sorted(listed.items()):
        path = os.path.join(root, name)
        if not os.path.isfile(path):
            problems.append("missing: " + name)
            continue
        with open(path, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != digest:
                problems.append("differs: " + name)
    # assets_off/ holds the tables that are not offered yet.
    for folder in ("assets", "assets_off"):
        for base, _, files in os.walk(os.path.join(root, folder)):
            for file in files:
                name = os.path.relpath(os.path.join(base, file), root).replace(os.sep, "/")
                if make_all_only and name.startswith(TABLE_A):
                    continue
                if name.endswith(".png") and name not in listed:
                    problems.append("not in SHA256SUMS: " + name)
    if problems:
        sys.exit("\n".join(problems))
    print("check_sums: %d file(s) ok" % len(listed))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--make-all"]
    main(args[0] if args else os.path.normpath(os.path.join(HERE, "..", "..")), "--make-all" in sys.argv[1:])
