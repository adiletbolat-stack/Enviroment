"""Privacy allowlist helpers shared by dataset adapters."""
from __future__ import annotations


IDENTIFIER_TOKENS = ("email", "phone", "prolific", "worker", "responseid", "ipaddress", "latitude", "longitude", "name", "address")


def reject_identifier_columns(columns: list[str] | tuple[str, ...]) -> None:
    if any(any(token in name.lower().replace("_", "") for token in IDENTIFIER_TOKENS) for name in columns):
        raise ValueError("Identifier-like columns rejected by privacy preflight")
