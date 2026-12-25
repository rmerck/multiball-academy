#!/usr/bin/env python3
"""End-to-end check that the game refuses to start with altered assets.

Copies the built executable and its assets to a scratch directory, confirms
it runs, then damages the assets and confirms each run is refused with exit
code 1 and an integrity message. Every shipped asset is covered, whatever it
holds (pictures, sounds, JSON), in every damage kind:

  - each file damaged alone, the kinds taken in turn, is refused;
  - each kind done to every file at once is reported for every file by name.

The game checks every asset before it decides, whatever it has already found
wrong, so the second shows that each file is checked against each kind, and
the first that one bad file is enough. (A run for every file and kind took
longer than the test is given.) Runs are made in parallel, each worker in its
own copy, and only the damaged file is put back.

When the executable is inside a macOS application bundle
(<name>.app/Contents/MacOS/<executable>), the whole bundle is copied and the
assets damaged are the ones in its Contents/Resources/assets. A signed
bundle's seal no longer verifies after that, which is expected: what is
tested here is the game's own refusal, not the system's.

Usage: test_asset_integrity.py <pinball-executable> <scratch-dir>
"""
import concurrent.futures
import os
import queue
import shutil
import subprocess
import sys
from pathlib import Path

# A run takes a second or two, several more under the sanitizers with every
# worker busy; this only turns a hang into a failure.
RUN_SECONDS = 180


def run(exe: Path):
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    # Output is decoded leniently: a crash may print anything.
    try:
        result = subprocess.run([str(exe), "--frames", "40"], env=env, capture_output=True,
                                text=True, errors="replace", timeout=RUN_SECONDS)
    except subprocess.TimeoutExpired:
        return None, "no exit within %d seconds" % RUN_SECONDS
    return result.returncode, result.stdout + result.stderr


# The damage kinds. A file may be a hard link to the pristine copy, so none
# writes into it: each takes the name away first.
def rewrite(target: Path, data: bytes):
    target.unlink()
    target.write_bytes(data)


def flip_bit(target: Path, data: bytes):
    changed = bytearray(data)
    changed[len(changed) // 2] ^= 0x01
    rewrite(target, bytes(changed))


def append_byte(target: Path, data: bytes):
    rewrite(target, data + b"\x00")


def truncate(target: Path, data: bytes):
    rewrite(target, data[:-1])


def empty(target: Path, data: bytes):
    rewrite(target, b"")


def delete(target: Path, data: bytes):
    target.unlink()


# A FIFO or a directory in place of the file must be refused at once, not
# opened (opening a FIFO with no writer would block forever).
def make_fifo(target: Path, data: bytes):
    target.unlink()
    os.mkfifo(target)


# A symbolic link is refused even when it points at the right bytes.
def link_to_genuine(target: Path, data: bytes):
    genuine = target.with_name(target.name + ".real")
    target.rename(genuine)
    os.symlink(genuine, target)


def make_directory(target: Path, data: bytes):
    target.unlink()
    target.mkdir()


KINDS = [("one bit flipped", flip_bit), ("one byte appended", append_byte),
         ("truncated", truncate), ("emptied", empty), ("deleted", delete)]
if hasattr(os, "mkfifo"):
    KINDS.append(("replaced by a FIFO", make_fifo))
if os.name == "posix":
    KINDS.append(("replaced by a link to a genuine copy", link_to_genuine))
KINDS.append(("replaced by a directory", make_directory))


def place(source, target):
    """A hard link where the file system has them, else a copy."""
    try:
        os.link(source, target)
    except OSError:
        shutil.copy2(source, target)


class Copy:
    """One worker's copy of the game."""

    def __init__(self, home: Path, pristine: Path, exe_in: Path):
        shutil.copytree(pristine, home, symlinks=True, copy_function=place)
        self.exe = home / exe_in
        self.assets = self.exe.parent / "assets"
        if self.exe.parent.name == "MacOS":
            self.assets = self.exe.parents[1] / "Resources" / "assets"
        self.pristine = pristine / self.assets.relative_to(home)

    def restore(self, rel: Path):
        target = self.assets / rel
        if target.is_dir() and not target.is_symlink():
            target.rmdir()
        elif os.path.lexists(target):
            target.unlink()
        genuine = target.with_name(target.name + ".real")
        if os.path.lexists(genuine):
            genuine.unlink()
        place(self.pristine / rel, target)


def refusal_problems(code, output, names):
    """What is wrong with a run that should have been refused over `names`."""
    problems = []
    if code != 1:
        problems.append("expected exit 1, got %s" % code)
    unreported = [n for n in names if "Asset %s: " % n not in output]
    if unreported:
        problems.append("no asset error for %s" % ", ".join(unreported[:20]))
    if "Sanitizer" in output or "runtime error" in output:
        problems.append("sanitizer report")
    return "%s\n%s" % ("; ".join(problems), output[-4000:]) if problems else None


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    source_exe = Path(sys.argv[1]).resolve()
    scratch = Path(sys.argv[2]).resolve()
    # <name>.app/Contents/MacOS/<executable>, or a plain executable.
    bundle = None
    if (source_exe.parent.name == "MacOS" and source_exe.parent.parent.name == "Contents"
            and source_exe.parents[2].suffix == ".app"):
        bundle = source_exe.parents[2]
        source_assets = bundle / "Contents" / "Resources" / "assets"
    else:
        source_assets = source_exe.parent / "assets"
    if not source_exe.is_file() or not source_assets.is_dir():
        print("FAIL: %s or its assets directory %s is missing" % (source_exe, source_assets))
        return 1

    # Only ever remove a directory this script created.
    marker = scratch / ".asset_integrity_scratch"
    if scratch.exists():
        if not marker.exists():
            print("FAIL: %s exists and is not a scratch directory" % scratch)
            return 1
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    marker.touch()

    pristine = scratch / "pristine"
    if bundle is not None:
        shutil.copytree(bundle, pristine / bundle.name, symlinks=True)
        exe_in = Path(bundle.name) / "Contents" / "MacOS" / source_exe.name
        assets_in = Path(bundle.name) / "Contents" / "Resources" / "assets"
    else:
        pristine.mkdir()
        shutil.copy2(source_exe, pristine / source_exe.name)
        shutil.copytree(source_assets, pristine / "assets")
        exe_in = Path(source_exe.name)
        assets_in = Path("assets")

    files = sorted(p.relative_to(pristine / assets_in)
                   for p in (pristine / assets_in).rglob("*") if p.is_file())
    if not files:
        print("FAIL: no assets in %s" % source_assets)
        return 1

    workers = max(1, min(8, os.cpu_count() or 1))
    copies = [Copy(scratch / ("copy%d" % i), pristine, exe_in) for i in range(workers)]
    failures = []

    def expect_ok(label, copy):
        code, output = run(copy.exe)
        if code != 0:
            failures.append("%s: expected a clean run, got exit %s\n%s" % (label, code, output))

    expect_ok("intact", copies[0])

    free = queue.Queue()
    for copy in copies:
        free.put(copy)

    def alone(index):
        rel = files[index]
        label, damage = KINDS[index % len(KINDS)]
        copy = free.get()
        try:
            damage(copy.assets / rel, (copy.pristine / rel).read_bytes())
            code, output = run(copy.exe)
            copy.restore(rel)
        finally:
            free.put(copy)
        problem = refusal_problems(code, output, [rel.as_posix()])
        return "%s %s: %s" % (rel, label, problem) if problem else None

    def every(kind):
        label, damage = kind
        copy = free.get()
        try:
            for rel in files:
                damage(copy.assets / rel, (copy.pristine / rel).read_bytes())
            code, output = run(copy.exe)
            for rel in files:
                copy.restore(rel)
        finally:
            free.put(copy)
        problem = refusal_problems(code, output, [rel.as_posix() for rel in files])
        return "every file %s: %s" % (label, problem) if problem else None

    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(every, KINDS)) + list(pool.map(alone, range(len(files))))
    failures.extend(r for r in results if r)

    # Every copy is whole again. An extra file that is not in the manifest is
    # simply never opened.
    for i, copy in enumerate(copies):
        expect_ok("restored copy %d" % i, copy)
    (copies[0].assets / "sprites").mkdir(exist_ok=True)
    (copies[0].assets / "sprites" / "unlisted.png").write_bytes(b"not a png")
    expect_ok("unlisted extra file", copies[0])

    shutil.rmtree(scratch)
    if failures:
        for f in failures[:50]:
            print("FAIL " + f)
        print("FAIL: %d case(s)" % len(failures))
        return 1
    print("asset integrity: %d file(s), %d damage kinds, all tampering refused"
          % (len(files), len(KINDS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
