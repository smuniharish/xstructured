"""Deterministic JSON Schema canonicalization and fingerprints."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from ._resolve import resolve_schema, strip_annotations
from .introspection import SchemaInfo
from .named import NamedSchemas
from .options import SchemaRequest

__all__ = [
    "CanonicalSchemaRequest",
    "FingerprintRequest",
    "canonical_schema_json",
    "fingerprint_schema",
]


class CanonicalSchemaRequest(SchemaRequest):
    """Select the schema and whether its canonical JSON keeps annotations."""

    include_metadata: bool = False


class FingerprintRequest(CanonicalSchemaRequest):
    """Canonical schema settings plus a fixed-length digest algorithm."""

    algorithm: str = "sha256"


# JSON Schema annotation keywords: they document a schema without changing which
# instances are valid.
_ANNOTATIONS = frozenset(
    {
        "$comment",
        "default",
        "deprecated",
        "description",
        "examples",
        "readOnly",
        "title",
        "writeOnly",
    }
)


def canonical_schema_json(request: CanonicalSchemaRequest) -> str:
    """Return a stable, compact JSON serialization of a schema.

    Args:
        request: Schema target, options and annotation policy.

    Raises:
        SchemaError: If *target* cannot be introspected.
    """
    target, options = request.target, request.options
    include_metadata = request.include_metadata
    keywords = frozenset() if include_metadata else _ANNOTATIONS
    resolved = resolve_schema(target, options=options)
    document: Any
    if isinstance(resolved, NamedSchemas):
        document = {
            "payload_key": resolved.spec.payload_key,
            "schema_key": resolved.spec.schema_key,
            "schemas": {
                name: strip_annotations(
                    info.json_schema, keywords, sort_required=True
                )
                for name, info in resolved.schemas.items()
            },
        }
    else:
        schema = (
            resolved.json_schema
            if isinstance(resolved, SchemaInfo)
            else resolved
        )
        document = strip_annotations(schema, keywords, sort_required=True)
    return json.dumps(
        document, ensure_ascii=True, separators=(",", ":"), sort_keys=True
    )


def fingerprint_schema(request: FingerprintRequest) -> str:
    """Hash a schema's canonical JSON (see `canonical_schema_json`).

    Two schemas that differ only in annotations such as titles and descriptions, or in
    the order of ``required`` fields, share a fingerprint; any change to types,
    constraints, or required fields changes it.

    Args:
        request: Schema target, canonicalization settings and digest algorithm.

    Returns:
        The hexadecimal digest.

    Raises:
        ValueError: If *algorithm* is unavailable or has a variable-length digest.
        SchemaError: If *target* cannot be introspected.
    """
    algorithm = request.algorithm
    try:
        hasher = hashlib.new(algorithm)
    except ValueError as exc:
        raise ValueError(f"Unsupported digest algorithm {algorithm!r}") from exc
    if hasher.digest_size == 0:
        raise ValueError(
            f"Variable-length digest algorithm {algorithm!r} is not supported"
        )
    hasher.update(canonical_schema_json(request).encode())
    return hasher.hexdigest()
