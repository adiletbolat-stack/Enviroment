"""Fail-closed dataset provenance/governance checks for E2 empirical mode."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


class GovernanceError(ValueError):
    """Empirical run blocked by missing or inconsistent governance evidence."""


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_empirical_manifest(input_path: str | Path, manifest_path: str | Path) -> dict[str, Any]:
    """Validate evidence references; a manifest is not itself legal approval."""
    source = Path(input_path).resolve(strict=True)
    manifest_file = Path(manifest_path).resolve(strict=True)
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    required = (
        "dataset_release", "source_repository_url", "source_commit", "dataset_sha256",
        "data_use_authorization", "privacy_review", "schema_version", "protocol_version",
        "protocol_sha256",
        "schema_status", "protocol_status", "empirical_execution_approved", "authorization_document",
        "protocol_approval_document",
    )
    missing = [key for key in required if key not in manifest or manifest[key] is None or manifest[key] == ""]
    if missing:
        raise GovernanceError(f"Manifest missing required fields: {', '.join(missing)}")
    if manifest["protocol_status"] != "approved" or manifest["empirical_execution_approved"] is not True:
        raise GovernanceError("Empirical execution requires human-approved protocol and execution status")
    if manifest["data_use_authorization"] != "documented" or manifest["privacy_review"] != "approved_deidentified_release":
        raise GovernanceError("Documented data-use authorization and privacy-reviewed release are required")
    if manifest["schema_version"] != "ai-loss-e2-v1.1" or manifest["protocol_version"] != "ai-loss-e2-protocol-v1.1":
        raise GovernanceError("Schema or protocol version is not approved by this implementation")
    if manifest["schema_status"] != "approved":
        raise GovernanceError("The input schema has not been approved")
    if manifest["source_repository_url"].rstrip("/") != "https://github.com/Ethical-Intelligence-Lab/ai_loss":
        raise GovernanceError("Manifest source repository does not match the audited source")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", str(manifest["dataset_sha256"])):
        raise GovernanceError("Dataset SHA-256 must be a 64-character hexadecimal digest")
    authorization_reference = Path(manifest["authorization_document"]).resolve()
    protocol_reference = Path(manifest["protocol_approval_document"]).resolve()
    if authorization_reference == manifest_file or protocol_reference == manifest_file:
        raise GovernanceError("Approval evidence must be separate from the manifest")
    if authorization_reference == protocol_reference:
        raise GovernanceError("Data-use and protocol approval must be separate records")
    authorization_file = (manifest_file.parent / manifest["authorization_document"]).resolve()
    protocol_file = (manifest_file.parent / manifest["protocol_approval_document"]).resolve()
    if not authorization_file.is_file() or not protocol_file.is_file():
        raise GovernanceError("Referenced human authorization and protocol approval documents must exist")
    try:
        authorization = json.loads(authorization_file.read_text(encoding="utf-8"))
        protocol = json.loads(protocol_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GovernanceError("Human approval records must be readable JSON documents") from exc
    if (authorization.get("decision") != "approved" or authorization.get("dataset_sha256") != manifest["dataset_sha256"]
            or not authorization.get("approved_by") or not authorization.get("approved_at") or not authorization.get("rights_basis")):
        raise GovernanceError("Data-use authorization record does not approve this exact dataset release")
    if (protocol.get("decision") != "approved" or protocol.get("protocol_version") != manifest["protocol_version"]
            or protocol.get("protocol_sha256") != manifest["protocol_sha256"]
            or not protocol.get("approved_by") or not protocol.get("approved_at")):
        raise GovernanceError("Protocol approval record does not approve this protocol version")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", str(manifest["protocol_sha256"])):
        raise GovernanceError("Protocol SHA-256 must be a 64-character hexadecimal digest")
    protocol_file_current = Path(__file__).resolve().parents[2] / "docs" / "AI_LOSS_E2_ANALYSIS_PROTOCOL.md"
    if sha256_file(protocol_file_current).lower() != str(manifest["protocol_sha256"]).lower():
        raise GovernanceError("Protocol SHA-256 does not match the checked-in protocol content")
    if source.suffix.lower() != ".csv" or "fixture" in str(source).lower() or "synthetic" in str(source).lower():
        raise GovernanceError("Empirical mode rejects fixture/synthetic inputs")
    actual_hash = sha256_file(source)
    if actual_hash.lower() != str(manifest["dataset_sha256"]).lower():
        raise GovernanceError("Dataset checksum does not match the manifest")
    return {"input_path": str(source), "dataset_sha256": actual_hash, "manifest": manifest}
