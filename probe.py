"""Read public web status only. No auth, redirects, retries or response-body logs."""

import datetime
import http.client
import json
import os
import re
import signal
import ssl
import sys

SITES = {
    "production": ("radius.appku.cloud", False),
    "staging": ("staging.radius.appku.cloud", True),
}
EXPECTED_RELEASE = ("3.0.24", "2026-11-27")
MAX_BYTES = 65536


def deadline(signum, frame):
    raise TimeoutError("request deadline")


def classify(route, body, host, preview):
    if not isinstance(body, dict):
        return False, "Unexpected JSON"
    if route == "/health":
        ready = body.get("status") == "ready" and body.get("service") == "radiuscloud-v2-web"
        return ready, "ready" if ready else "Unexpected health or service"
    release = body.get("applicationRelease")
    if not isinstance(release, dict):
        return False, "Missing release"
    version, date = release.get("version"), release.get("releaseDate")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,3}){2}", version):
        return False, "Invalid version"
    if not isinstance(date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date):
        return False, "Invalid release date"
    if body.get("platformHost") != host or body.get("workspacePreviewEnabled") is not preview:
        return False, "Unexpected host or preview mode"
    detail = f"v{version} ({date}), preview={str(preview).lower()}"
    if (version, date) != EXPECTED_RELEASE:
        return False, f"{detail}; release differs from reference"
    return True, detail


def observe(route, host, preview):
    conn = http.client.HTTPSConnection(host, timeout=12, context=ssl.create_default_context())
    status = None
    signal.alarm(15)
    try:
        conn.request("GET", route, headers={"Accept": "application/json"})
        with conn.getresponse() as resp:
            status = resp.status
            if status != 200:
                return False, status, "Unexpected HTTP response"
            if resp.headers.get_content_type() != "application/json":
                return False, status, "Expected JSON"
            raw = resp.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                return False, status, "Response over limit"
        try:
            ok, detail = classify(route, json.loads(raw.decode("utf-8")), host, preview)
        except (ValueError, RecursionError):
            return False, status, "Invalid JSON"
        return ok, status, detail
    except (OSError, http.client.HTTPException):
        return False, status, "Inconclusive: network, TLS or incomplete response"
    finally:
        signal.alarm(0)
        conn.close()


def main():
    signal.signal(signal.SIGALRM, deadline)
    scope = os.environ["PROBE_SCOPE"]
    if scope not in {"both", "production"}:
        raise ValueError("Invalid scope")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    rows = [f"Public HTTPS check: {now}", "", "| Site | Endpoint | HTTP | Observation |",
            "|---|---|---|---|"]
    passed = True
    for site, (host, preview) in SITES.items():
        if site == "staging" and scope != "both":
            continue
        for route in ("/health", "/runtime-config.json"):
            ok, status, detail = observe(route, host, preview)
            passed = passed and ok
            row = f"| {site} | {route} | {status or '-'} | {detail} |"
            rows.append(row)
            print(row, flush=True)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        summary.write("\n".join(rows) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
