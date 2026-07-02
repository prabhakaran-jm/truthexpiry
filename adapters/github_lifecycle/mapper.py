from __future__ import annotations

import re
from datetime import date

from adapters.github_lifecycle.errors import GitHubLifecycleResponseError
from truthexpiry.models.claim import ClaimKey
from truthexpiry.models.evidence import LifecycleRecord, LifecycleState

_PREFIX_RECORD = "te:record:"
_PREFIX_STATE = "te:state:"
_PREFIX_VALUE = "te:value:"
_PREFIX_EFFECTIVE = "te:effective:"
_PREFIX_ENTITY = "te:entity:"
_PREFIX_ATTRIBUTE = "te:attribute:"
_PREFIX_SCOPE = "te:scope:"
_PREFIX_SUPERSEDES = "te:supersedes:"

_DEMO_CORE_RECORD_IDS = frozenset({"PROD-481", "PROD-482", "PROD-510", "PROD-511"})

_TITLE_RE = re.compile(
    r"^(?P<record_id>PROD-[0-9]+(?:-[A-Z])?)\s*[\u2014\u2013\-]\s*"
    r"(?P<entity>[\w_]+)\s+(?P<attribute>[\w_]+)\s*\((?P<scope>[^)]+)\)\s*$"
)


def build_issue_labels(
    *,
    record_id: str,
    entity: str,
    attribute: str,
    scope: dict[str, str],
    value: str,
    state: str,
    effective_date: str,
    supersedes_record_id: str | None = None,
) -> list[str]:
    labels = [
        f"{_PREFIX_RECORD}{record_id}",
        f"{_PREFIX_ENTITY}{entity}",
        f"{_PREFIX_ATTRIBUTE}{attribute}",
        f"{_PREFIX_STATE}{state}",
        f"{_PREFIX_VALUE}{value}",
        f"{_PREFIX_EFFECTIVE}{effective_date}",
    ]
    for field, field_value in sorted(scope.items()):
        labels.append(f"{_PREFIX_SCOPE}{field}={field_value}")
    if supersedes_record_id:
        labels.append(f"{_PREFIX_SUPERSEDES}{supersedes_record_id}")
    return labels


def build_issue_title(
    *,
    record_id: str,
    entity: str,
    attribute: str,
    scope: dict[str, str],
) -> str:
    scope_bits = ", ".join(f"{field}={value}" for field, value in sorted(scope.items()))
    return f"{record_id} — {entity} {attribute} ({scope_bits})"


def build_issue_body(
    *,
    record_id: str,
    entity: str,
    attribute: str,
    scope: dict[str, str],
    value: str,
    state: str,
    effective_date: str,
    supersedes_record_id: str | None = None,
) -> str:
    scope_bits = ", ".join(
        f"{field}={field_value}" for field, field_value in sorted(scope.items())
    )
    lines = [
        "Synthetic lifecycle evidence for TruthExpiry demos.",
        "",
        f"Record ID: {record_id}",
        f"Entity: {entity}",
        f"Attribute: {attribute}",
        f"Scope: {scope_bits}",
        f"Value: {value}",
        f"State: {state}",
        f"Effective date: {effective_date}",
    ]
    if supersedes_record_id:
        lines.append(f"Supersedes: {supersedes_record_id}")
    lines.append("")
    lines.append(
        "TruthExpiry reads te:* labels when present, otherwise parses this body and title. "
        "It does not assign validity."
    )
    return "\n".join(lines)


def demo_core_record_ids() -> frozenset[str]:
    return _DEMO_CORE_RECORD_IDS


def _label_names(issue: dict[str, object]) -> list[str]:
    labels_obj = issue.get("labels")
    if not isinstance(labels_obj, list):
        return []
    names: list[str] = []
    for label in labels_obj:
        if not isinstance(label, dict):
            continue
        name = label.get("name")
        if isinstance(name, str):
            names.append(name)
    return names


def _label_value(labels: list[str], prefix: str) -> str | None:
    for label in labels:
        if label.startswith(prefix):
            value = label[len(prefix) :].strip()
            if value:
                return value
    return None


def _scope_from_labels(labels: list[str]) -> dict[str, str]:
    scope: dict[str, str] = {}
    for label in labels:
        if not label.startswith(_PREFIX_SCOPE):
            continue
        pair = label[len(_PREFIX_SCOPE) :]
        if "=" not in pair:
            continue
        key, value = pair.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key and value:
            scope[key] = value
    return scope


def _scope_from_text(scope_text: str) -> dict[str, str]:
    scope: dict[str, str] = {}
    for part in scope_text.split(","):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        key = key.strip()
        value = value.strip()
        if key and value:
            scope[key] = value
    return scope


def _body_field(body: str, field: str) -> str | None:
    prefix = f"{field}:"
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith(prefix.lower()):
            return stripped.split(":", 1)[1].strip()
    return None


def _metadata_from_labels(labels: list[str]) -> dict[str, object] | None:
    if not any(label.startswith("te:") for label in labels):
        return None
    record_id = _label_value(labels, _PREFIX_RECORD)
    entity = _label_value(labels, _PREFIX_ENTITY)
    attribute = _label_value(labels, _PREFIX_ATTRIBUTE)
    state_raw = _label_value(labels, _PREFIX_STATE)
    value = _label_value(labels, _PREFIX_VALUE)
    effective_raw = _label_value(labels, _PREFIX_EFFECTIVE)
    if not all([record_id, entity, attribute, state_raw, value, effective_raw]):
        return None
    metadata: dict[str, object] = {
        "record_id": record_id,
        "entity": entity,
        "attribute": attribute,
        "state": state_raw,
        "value": value,
        "effective_date": effective_raw,
        "scope": _scope_from_labels(labels),
    }
    supersedes = _label_value(labels, _PREFIX_SUPERSEDES)
    if supersedes:
        metadata["supersedes_record_id"] = supersedes
    return metadata


def _metadata_from_body_and_title(
    issue: dict[str, object],
) -> dict[str, object] | None:
    title = issue.get("title")
    body = issue.get("body")
    if not isinstance(title, str) or not isinstance(body, str):
        return None

    match = _TITLE_RE.match(title.strip())
    if match is None:
        return None

    record_id = _body_field(body, "Record ID") or match.group("record_id")
    entity = _body_field(body, "Entity") or match.group("entity")
    attribute = _body_field(body, "Attribute") or match.group("attribute")
    scope_text = _body_field(body, "Scope") or match.group("scope")
    value = _body_field(body, "Value")
    state_raw = _body_field(body, "State")
    effective_raw = _body_field(body, "Effective date")
    if not all([record_id, entity, attribute, value, state_raw, effective_raw]):
        return None

    metadata: dict[str, object] = {
        "record_id": record_id,
        "entity": entity,
        "attribute": attribute,
        "state": state_raw,
        "value": value,
        "effective_date": effective_raw,
        "scope": _scope_from_text(scope_text),
    }
    supersedes = _body_field(body, "Supersedes")
    if supersedes:
        metadata["supersedes_record_id"] = supersedes
    return metadata


def extract_issue_metadata(issue: dict[str, object]) -> dict[str, object] | None:
    labels = _label_names(issue)
    from_labels = _metadata_from_labels(labels)
    if from_labels is not None:
        return from_labels
    return _metadata_from_body_and_title(issue)


def map_issue_to_record(
    issue: dict[str, object],
    *,
    expected_key: ClaimKey,
) -> LifecycleRecord | None:
    if "pull_request" in issue:
        return None

    metadata = extract_issue_metadata(issue)
    if metadata is None:
        return None

    entity = str(metadata["entity"])
    attribute = str(metadata["attribute"])
    if entity != expected_key.entity or attribute != expected_key.attribute:
        return None

    scope = metadata.get("scope")
    if not isinstance(scope, dict) or scope != expected_key.scope.fields:
        return None

    record_id = str(metadata["record_id"])
    state_raw = str(metadata["state"])
    value = str(metadata["value"])
    effective_raw = str(metadata["effective_date"])
    supersedes_record_id = metadata.get("supersedes_record_id")
    supersedes = (
        str(supersedes_record_id) if supersedes_record_id not in (None, "") else None
    )
    try:
        state = LifecycleState(state_raw.upper())
    except ValueError as exc:
        raise GitHubLifecycleResponseError(
            f"Unsupported lifecycle state {state_raw!r} in GitHub issue metadata."
        ) from exc
    try:
        effective_date = date.fromisoformat(effective_raw)
    except ValueError as exc:
        raise GitHubLifecycleResponseError(
            f"Invalid effective date {effective_raw!r} in GitHub issue metadata."
        ) from exc
    return LifecycleRecord(
        record_id=record_id,
        key=expected_key,
        state=state,
        value=value,
        effective_date=effective_date,
        supersedes_record_id=supersedes,
    )
