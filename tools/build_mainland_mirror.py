"""Prepare and verify the public mirror for Chinese solo scores and ensemble arrangements."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException, HTTPSConnection
import json
from pathlib import Path
import shutil
import sys
import time
from urllib.parse import quote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_scores import ROOT, SCORE_BYTES, CATALOG_BYTES, MAX_SCORES, TOTAL_BYTES, require, score_path, validate_score, catalog_entry

from build_ensembles import payload as ensemble_payload

WORKERS = 16
MIRROR_HOST = "objectstorage-download.dzxh-tx.cn"
STORAGE_HOST = "qinbridge-scores-cn.cn-nb1.rains3.com"


def build(source: Path, output: Path) -> int:
    require(not output.exists(), "Output directory must not exist; use a fresh staging directory")
    directory = source / "scores"
    require(not directory.is_symlink() and not directory.parent.is_symlink(), "Symlinks are not allowed")
    entries, files = [], []
    total = 0
    # Sidecar provenance, English scores and repository code are intentionally outside this selection.
    paths = sorted(directory.rglob("*.qinscore"), key=lambda p: p.relative_to(source).as_posix())
    require(len(paths) <= MAX_SCORES, "Too many scores")
    for path in paths:
        require(not path.parent.is_symlink() and not path.is_symlink() and path.is_file(), "Scores must be regular files")
        relative = path.relative_to(source).as_posix()
        score_path(relative)
        with path.open("rb") as stream:
            raw = stream.read(SCORE_BYTES + 1)
        total += len(raw)
        require(total <= TOTAL_BYTES, "Mirror exceeds resource limits")
        entry = catalog_entry(relative, validate_score(raw, submission=True))
        if entry["language"] != "zh-CN":
            continue
        entries.append(entry)
        files.append((relative, raw))
    catalog = (json.dumps({"format": "qinbridge.catalog", "version": 1, "scores": entries},
                          ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    require(len(catalog) <= CATALOG_BYTES and total + len(catalog) <= TOTAL_BYTES, "Mirror exceeds byte limit")
    ensembles = ensemble_payload(source, maximum=TOTAL_BYTES - total - len(catalog))
    files.extend(("ensembles/" + name, raw) for name, raw in ensembles.items())
    # Validate every score before writing any uploadable output.
    (output / "scores").mkdir(parents=True)
    for relative, raw in files:
        (output / relative).parent.mkdir(exist_ok=True)
        (output / relative).write_bytes(raw)
    (output / "catalog.json").write_bytes(catalog)
    return len(entries)


def matches(connection, path, expected, headers):
    """Missing objects are upload candidates. Network and permission errors must stop publication."""
    for attempt in range(3):
        try:
            connection.request("GET", path, headers=headers)
            with connection.getresponse() as response:
                if response.status == 200:
                    data = response.read(len(expected) + 1)
                    if not response.isclosed():
                        connection.close()
                        if len(data) <= len(expected):
                            raise OSError("Incomplete download from mirror")
                        return False
                    return data == expected
                connection.close()
                if response.status == 404:
                    return False
                if response.status in (408, 429) or response.status >= 500:
                    raise OSError(f"Mirror returned HTTP {response.status}")
                raise ValueError(f"Unexpected mirror response: HTTP {response.status} for {path}")
        except (OSError, HTTPException):
            connection.close()
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def verify(output: Path, base_url: str, *, stage_changes: Path | None = None) -> int:
    uri = urlsplit(base_url)
    require(uri.scheme == "https" and uri.hostname and uri.username is None and uri.password is None
            and not uri.query and not uri.fragment, "Verification requires an HTTPS mirror root")
    headers = {"Accept-Encoding": "identity", "Cache-Control": "no-cache"}
    if uri.hostname in (MIRROR_HOST, STORAGE_HOST) and uri.port in (None, 443) and uri.path in ("", "/"):
        headers["Referer"] = f"https://{MIRROR_HOST}/"
    if stage_changes is not None:
        require(not stage_changes.exists(), "Use a fresh directory for changed files")
    catalog_raw = (output / "catalog.json").read_bytes()
    catalog = json.loads(catalog_raw)
    for entry in catalog["scores"]:
        score_path(entry["file"])
        require(entry["language"] == "zh-CN", "Unexpected mirror language")
    paths = ["catalog.json", *(entry["file"] for entry in catalog["scores"])]
    paths.extend("ensembles/" + name for name in ensemble_payload(output))

    def compare(batch):
        # Each worker owns its connection and reuses it for successive downloads.
        connection = HTTPSConnection(uri.hostname, uri.port, timeout=20)
        try:
            changed = []
            for relative in batch:
                path = uri.path.rstrip("/") + "/" + quote(relative, safe="/")
                if not matches(connection, path, (output / relative).read_bytes(), headers):
                    require(stage_changes is not None, "Public mirror differs from the validated payload: " + relative)
                    changed.append(relative)
            return changed
        finally:
            connection.close()

    workers = min(WORKERS, len(paths))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        batches = (paths[i::workers] for i in range(workers))
        changed = [path for batch in pool.map(compare, batches) for path in batch]
    if stage_changes is not None:
        # Only create the upload directory after every comparison succeeded.
        for relative in changed:
            destination = stage_changes / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(output / relative, destination)
        print(f"Compared {len(paths)} public objects, staged {len(changed)} new or changed files")
    return len(catalog["scores"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--verify-url", help="Verify a previously prepared payload against its public mirror")
    parser.add_argument("--stage-changes", type=Path, help="Stage missing or different objects for upload during comparison")
    args = parser.parse_args()
    if args.verify_url:
        count = verify(args.output, args.verify_url, stage_changes=args.stage_changes)
        if args.stage_changes is None:
            print(f"Verified {count} Chinese solo scores, ensembles and their catalogs through public HTTPS")
    elif args.stage_changes is not None:
        parser.error("--stage-changes requires --verify-url")
    else:
        count = build(ROOT, args.output)
        print(f"Prepared {count} Chinese solo scores, ensembles and their catalogs; no English solo scores or source notes")


if __name__ == "__main__":
    main()
