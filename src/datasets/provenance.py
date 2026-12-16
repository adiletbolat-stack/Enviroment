"""Reproducibility and input-integrity checks for E2 empirical mode."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


class GovernanceError(ValueError):
    """Empirical run blocked by missing or inconsistent technical inputs."""


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_empirical_manifest(
    input_path: str | Path, manifest_path: str | Path, *, expected_cohort_profile: str | None = None,
) -> dict[str, Any]:
    """Validate frozen protocol, cohort, schema version, and exact input hash.

    External authorization, licensing, consent, provenance, and ethics statuses
    are retained as metadata, but unresolved status alone is not an established
    prohibition and is not an execution gate.
    """
    source = Path(input_path).resolve(strict=True)
    manifest_file = Path(manifest_path).resolve(strict=True)
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    required = (
        "dataset_release", "source_repository_url", "dataset_sha256",
        "schema_version", "protocol_version", "protocol_sha256",
        "protocol_status", "analysis_cohort_profile",
    )
    missing = [key for key in required if key not in manifest or manifest[key] is None or manifest[key] == ""]
    if missing:
        raise GovernanceError(f"Manifest missing required fields: {', '.join(missing)}")
    if manifest["protocol_status"] != "researcher_approved_frozen":
        raise GovernanceError("Empirical execution requires the frozen researcher-approved protocol")
    if manifest["schema_version"] != "ai-loss-e2-v1.3" or manifest["protocol_version"] != "ai-loss-e2-protocol-v1.2":
        raise GovernanceError("Schema or protocol version is not approved by this implementation")
    if manifest["analysis_cohort_profile"] not in {"observable_screening", "verified_original_eligibility"}:
        raise GovernanceError("Manifest analysis cohort profile is not recognized")
    if expected_cohort_profile is not None and manifest["analysis_cohort_profile"] != expected_cohort_profile:
        raise GovernanceError("Manifest analysis cohort differs from the versioned repository profile")
    if not str(manifest["source_repository_url"]).startswith(("https://", "http://")):
        raise GovernanceError("Dataset source must be identified by an HTTP(S) repository or release URL")
    if "REPLACE_" in str(manifest["dataset_release"]):
        raise GovernanceError("Execution manifest still contains template placeholders")
    source_commit = manifest.get("source_commit")
    if source_commit not in (None, "") and not re.fullmatch(r"[0-9a-fA-F]{40,64}", str(source_commit)):
        raise GovernanceError("Optional upstream revision, when supplied, must be an immutable commit identifier")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", str(manifest["dataset_sha256"])):
        raise GovernanceError("Dataset SHA-256 must be a 64-character hexadecimal digest")
    external_status = manifest.get("external_status", {})
    if not isinstance(external_status, dict):
        raise GovernanceError("External status metadata must be an object when supplied")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", str(manifest["protocol_sha256"])):
        raise GovernanceError("Protocol SHA-256 must be a 64-character hexadecimal digest")
    protocol_file_current = Path(__file__).resolve().parents[2] / "docs" / "empirical_revision" / "RESEARCH_PROTOCOL.md"
    if sha256_file(protocol_file_current).lower() != str(manifest["protocol_sha256"]).lower():
        raise GovernanceError("Protocol SHA-256 does not match the checked-in protocol content")
    if source.suffix.lower() != ".csv" or "fixture" in str(source).lower() or "synthetic" in str(source).lower():
        raise GovernanceError("Empirical mode rejects fixture/synthetic inputs")
    actual_hash = sha256_file(source)
    if actual_hash.lower() != str(manifest["dataset_sha256"]).lower():
        raise GovernanceError("Dataset checksum does not match the manifest")
    return {"input_path": str(source), "dataset_sha256": actual_hash, "manifest": manifest, "external_status": external_status}
