"""Activate a complete writable node bundle before ComfyUI starts."""

import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile


def carry_state(previous, nodes, shipped, retired):
    """Merge only user-created paths. The new image wins name conflicts."""
    def ignore(directory, names):
        relative = Path(directory).relative_to(previous)
        skipped = set()
        for name in names:
            path = relative / name
            old, new = previous / path, nodes / path
            if name == "__pycache__" or str(path) in shipped or path.parts[0] in retired:
                skipped.add(name)
            elif new.is_symlink() or new.exists():
                if old.is_symlink() or not old.is_dir() or not new.is_dir():
                    skipped.add(name)
        return skipped

    shutil.copytree(previous, nodes, ignore=ignore, symlinks=True, dirs_exist_ok=True)


def activate(source: Path, data: Path, version: str) -> None:
    bundles = data / ".node-bundles"
    bundles.mkdir(exist_ok=True)
    active = data / "custom_nodes"
    legacy = bundles / "before-versioning"
    # A data volume can be shared by two starters. Publish only complete trees.
    with (bundles / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = active.resolve() if active.is_symlink() else None
        entries = {item.name for item in source.iterdir()}
        if previous and previous.parent.parent == bundles:
            record = json.loads((previous.parent / "bundle.json").read_text())
            if record["version"] == version:
                return
            shipped = set(record["files"])
            retired = set(record["entries"]) - entries
        else:
            # Older images mixed bundled code and runtime data without a manifest.
            # Retain these directories intact; only unambiguous user nodes migrate.
            previous = active if active.is_dir() else legacy
            shipped = entries
            retired = set()

        release = Path(tempfile.mkdtemp(dir=bundles, prefix="release-"))
        try:
            nodes = release / "nodes"
            shutil.copytree(source, nodes, symlinks=True)
            files = [str(p.relative_to(nodes)) for p in nodes.rglob("*") if p.is_symlink() or not p.is_dir()]
            record = {"version": version, "entries": sorted(entries), "files": files}
            (release / "bundle.json").write_text(json.dumps(record))
            if previous.is_dir():
                carry_state(previous, nodes, shipped, retired)

            link = release / "activate"
            link.symlink_to(nodes.relative_to(data))
            if active.is_dir() and not active.is_symlink():
                active.rename(legacy)
            os.replace(link, active)
        except Exception:
            shutil.rmtree(release)
            raise


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    activate(root / "custom_nodes", Path(sys.argv[1]).resolve(), (root / "node-bundle.version").read_text().strip())
