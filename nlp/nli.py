"""NLI for the geotagger, served by wiig-nli.

Same interface as nlp_service's in-process nlp/nli.py (classify() returning the
zero-shot pipeline's {"labels", "scores"}, best first), so the geotagger's code
is unchanged. The model itself lives once, in wiig-nli.
"""
import os

import httpx

NLI_URL = os.environ.get("NLI_URL", "http://wiig-nli:8000").rstrip("/")
NLI_TIMEOUT = float(os.environ.get("NLI_TIMEOUT", "60"))

_client: httpx.Client | None = None


def _get_client() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(base_url=NLI_URL, timeout=NLI_TIMEOUT)
    return _client


def ready() -> bool:
    try:
        return _get_client().get("/readyz").status_code == 200
    except httpx.HTTPError:
        return False


def classify(
    text: str,
    labels: list[str],
    multi_label: bool = True,
    hypothesis_template: str = "{}",
) -> dict:
    r = _get_client().post("/nli/classify", json={
        "text": text, "labels": labels, "multi_label": multi_label,
        "hypothesis_template": hypothesis_template})
    r.raise_for_status()
    body = r.json()
    return {"labels": body["labels"], "scores": body["scores"], "sequence": text}
