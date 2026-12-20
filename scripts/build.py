"""Build the CLI without bundling its installed runtime dependencies."""

import shutil
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "dist" / "soccer-match-calendar-sync.pyz"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="match-sync-build-") as directory:
        source = Path(directory)
        for name in ("match_sync.py", "sportscore_client.py"):
            module = ROOT / name
            compile(module.read_bytes(), str(module), "exec")
            shutil.copyfile(module, source / name)
        shutil.copyfile(ROOT / "targets.json", source / "targets.json")
        ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
        zipapp.create_archive(
            source,
            target=ARTIFACT,
            interpreter="/usr/bin/env python3",
            main="match_sync:main",
            compressed=True,
        )
    print(f"Built {ARTIFACT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
