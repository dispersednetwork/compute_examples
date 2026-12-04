"""Activate writable bundled nodes without replacing the custom_nodes mount."""

import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile


# ComfyUI skips directories ending in .disabled during discovery and prestartup.
STORE = ".node-bundles.disabled"


def relocated_target(src, dst, previous, entries):
    target = src.readlink()
    if target.is_absolute():
        return target
    original = Path(os.path.abspath(src.parent / target))
    if original.is_relative_to(previous):
        parts = original.relative_to(previous).parts
        if parts and parts[0] in entries:
            return target  # The target moves with the bundle.
    return os.path.relpath(original, dst.parent)


def carry_state(previous, nodes, directory, shipped, entries):
    """Merge runtime files from a retained node without restoring old image code."""
    for src in (previous / directory).iterdir():
        path = directory / src.name
        dst = nodes / path
        if src.name == "__pycache__" or str(path) in shipped or dst.is_symlink():
            continue
        if not src.is_symlink() and src.is_dir():
            if not dst.exists() or dst.is_dir():
                created = not dst.exists()
                dst.mkdir(exist_ok=True)
                carry_state(previous, nodes, path, shipped, entries)
                if created:
                    shutil.copystat(src, dst)
        elif not dst.exists():
            if src.is_symlink():
                dst.symlink_to(relocated_target(src, dst, previous, entries))
            else:
                shutil.copy2(src, dst)


def finish_activation(active, release, record):
    """Complete a published release, including after an interrupted rename."""
    if (release / "ready").exists():
        return
    backup = release / "replaced"
    backup.mkdir(exist_ok=True)
    entries = set(record["entries"])
    for name in sorted(entries.union(record["retired"])):
        entry = active / name
        target = Path(STORE) / "current" / "nodes" / name
        bundled = name in entries
        if entry.is_symlink() and entry.readlink() == target:
            if not bundled:
                entry.unlink()
            continue
        if not bundled and not record["legacy"]:
            continue  # A user replaced the retired node's managed link.
        if entry.exists() or entry.is_symlink():
            entry.rename(backup / name)
        if bundled:
            entry.symlink_to(target)
    (release / "ready").touch()


def activate(source: Path, data: Path, version: str) -> None:
    active = data / "custom_nodes"
    legacy = data / ".node-bundles"
    if not active.exists() and (legacy / "before-versioning").is_dir():
        # Recover if an older launcher stopped between renaming and activation.
        (legacy / "before-versioning").rename(active)
    active.mkdir(exist_ok=True)
    active = active.resolve()
    store = active / STORE
    store.mkdir(exist_ok=True)

    with (store / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        current = store / "current"
        previous = active
        record = {"entries": [], "files": []}
        if current.is_symlink():
            release = current.resolve()
            record = json.loads((release / "bundle.json").read_text())
            finish_activation(active, release, record)
            if record["version"] == version:
                return
            previous = release / "nodes"
        elif active.parent.parent == legacy and (active.parent / "bundle.json").is_file():
            # The previous layout linked the entire custom_nodes directory.
            record = json.loads((active.parent / "bundle.json").read_text())

        old_entries = set(record["entries"])
        shipped = set(record["files"])
        release = Path(tempfile.mkdtemp(dir=store, prefix="release-"))
        try:
            nodes = release / "nodes"
            shutil.copytree(source, nodes, symlinks=True)
            entries = {item.name for item in nodes.iterdir()}
            if STORE in entries:
                raise ValueError(f"Reserved custom node name: {STORE}")
            files = [str(p.relative_to(nodes)) for p in nodes.rglob("*") if p.is_symlink() or not p.is_dir()]
            for name in old_entries & entries:
                old, new = previous / name, nodes / name
                if not old.is_symlink() and not new.is_symlink() and old.is_dir() and new.is_dir():
                    carry_state(previous, nodes, Path(name), shipped, entries)

            record = {"version": version, "entries": sorted(entries), "files": files,
                      "retired": sorted(old_entries - entries), "legacy": previous == active}
            (release / "bundle.json").write_text(json.dumps(record))
            link = release / "activate"
            link.symlink_to(release.name)
            os.replace(link, current)
        except Exception:
            shutil.rmtree(release)
            raise
        finish_activation(active, release, record)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    activate(root / "custom_nodes", Path(sys.argv[1]).resolve(), (root / "node-bundle.version").read_text().strip())
