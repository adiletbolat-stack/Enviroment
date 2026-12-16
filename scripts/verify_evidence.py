"""Verify checksums in the curated publication-safe empirical evidence manifest."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "evidence" / "empirical" / "manifest.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        raise SystemExit("Evidence manifest has no artifact entries")
    failures: list[str] = []
    for item in artifacts:
        relative = Path(item["path"])
        if relative.is_absolute() or ".." in relative.parts:
            failures.append(f"unsafe path: {relative}")
            continue
        artifact = (ROOT / relative).resolve()
        if ROOT.resolve() not in artifact.parents:
            failures.append(f"path escapes repository: {relative}")
            continue
        if not artifact.is_file():
            failures.append(f"missing: {relative}")
            continue
        actual = sha256(artifact)
        if actual.lower() != str(item.get("sha256", "")).lower():
            failures.append(f"checksum mismatch: {relative}")
    if failures:
        print("Evidence verification failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"Verified {len(artifacts)} aggregate evidence artifacts; all SHA-256 checksums match.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
