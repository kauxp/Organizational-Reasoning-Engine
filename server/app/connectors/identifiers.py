import re

_PROJ    = re.compile(r'\b(PROJ-\d+)\b')
_ADR     = re.compile(r'\b(ADR-\d+)\b')
_INC     = re.compile(r'\b(INC-\d{4}-\d+)\b')
_VERSION = re.compile(r'\b(v\d+\.\d+\.\d+(?:-\w+)?)\b')
_SERVICE = re.compile(r'\b([a-z][a-z0-9-]*-service)\b')
_COMMIT  = re.compile(r'commit\s+([0-9a-f]{7,12})\b')


def extract(text: str) -> dict[str, str]:
    buckets: dict[str, set[str]] = {
        "issue_ids":    set(_PROJ.findall(text)),
        "adr_ids":      set(_ADR.findall(text)),
        "incident_ids": set(_INC.findall(text)),
        "versions":     set(_VERSION.findall(text)),
        "services":     set(_SERVICE.findall(text)),
        "commit_hashes": set(_COMMIT.findall(text)),
    }
    return {k: ", ".join(sorted(v)) for k, v in buckets.items() if v}
