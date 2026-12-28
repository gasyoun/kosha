"""Strict citation identity contract for future evidence consumers.

This pure check is not authorization or independent verification. Its evidence
must come from a trusted caller that has actually read the pinned archive,
verified its bytes, looked up the sense and confirmed rights. Do not feed raw
client claims into it. The existing lookup/comparison endpoints are unchanged.
"""
import hashlib
import re

from kosha.cite import release_asset_url


def verify_candidate(sid, response, asset_evidence=None, requested_v=None, *, parse_sense_id):
    if not isinstance(sid, str) or sid.count("@") != 1 or not sid.split("@")[1].strip():
        return "HOLD_PIN_REQUIRED"
    parsed = parse_sense_id(sid)
    if parsed is None:
        return "HOLD_BAD_ID"
    dc, L, n, version = parsed
    if n < 1 or version.strip() != version:
        return "HOLD_BAD_ID"
    if requested_v is not None and requested_v != version:
        return "HOLD_CONFLICTING_PIN"
    if not isinstance(response, dict):
        return "HOLD_RESPONSE_SHAPE"
    if response.get("data_version") != version:
        return "HOLD_RESPONSE_VERSION"
    rows = response.get("results")
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        return "HOLD_RESULT_CARDINALITY"
    row = rows[0]
    if (row.get("sense_id") != sid or row.get("dict") != dc or row.get("L") != L
            or type(row.get("sense_n")) is not int or row["sense_n"] != n):
        return "HOLD_RESPONSE_SENSE"
    text = row.get("text_raw")
    if not isinstance(text, str) or not text.strip():
        return "HOLD_RESPONSE_CONTENT"
    try:
        text_digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    except UnicodeEncodeError:
        return "HOLD_RESPONSE_CONTENT"
    expected_url = release_asset_url(version)
    if not expected_url:
        return "HOLD_NOT_RELEASE"
    if not isinstance(asset_evidence, dict) or asset_evidence.get("verified") is not True:
        return "HOLD_ASSET_UNVERIFIED"
    if asset_evidence.get("version") != version or asset_evidence.get("url") != expected_url:
        return "HOLD_ASSET_IDENTITY"
    digest = asset_evidence.get("archive_sha256")
    if (not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            or digest != asset_evidence.get("actual_archive_sha256")):
        return "HOLD_ASSET_DIGEST"
    if (asset_evidence.get("sense_id") != sid
            or asset_evidence.get("text_sha256") != text_digest):
        return "HOLD_ASSET_SENSE_CONTENT"
    if asset_evidence.get("rights") != "approved":
        return "HOLD_RIGHTS"
    return "CONTRACT_MATCH_ONLY"
