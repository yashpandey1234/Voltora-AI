import os
import requests
from urllib.parse import quote

BASE = os.getenv("METERMIND_API_URL", "http://127.0.0.1:8000/api/v1").rstrip("/")

def call(method, path, token=None, **kwargs):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        r = requests.request(method, BASE + path, headers=headers, timeout=120, **kwargs)
    except requests.RequestException as exc:
        raise RuntimeError("Backend unavailable or request timed out.") from exc
    if not r.ok:
        try:
            detail = r.json().get("detail", r.reason)
        except ValueError:
            detail = r.reason
        raise RuntimeError(f"HTTP {r.status_code}: {detail}")
    return None if r.status_code == 204 else r.json()

def reading_path(identifier):
    return "/readings/" + quote(identifier.strip(), safe="")
