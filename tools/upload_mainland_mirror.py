"""Publish only the changed objects staged by build_mainland_mirror.py."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_mainland_mirror import MIRROR_HOST
from validate_scores import require, score_path

ENDPOINT = "https://cn-nb1.rains3.com"
BUCKET = "qinbridge-scores-cn"
CATALOGS = ("ensembles/catalog.json", "catalog.json")


def set_source(request, **kwargs):
    # Rainyun also checks Referer on authenticated writes. Keep it on the fixed S3 endpoint.
    require(request.method == "PUT" and request.url.startswith(f"{ENDPOINT}/{BUCKET}/"),
            "Unexpected mirror upload destination")
    request.headers["Referer"] = f"https://{MIRROR_HOST}/"


def storage_client():
    from botocore.config import Config
    from botocore.session import get_session

    require(os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY"),
            "Configure both mirror credentials in the upload step")
    config = Config(signature_version="s3v4", s3={"addressing_style": "path", "payload_signing_enabled": True},
                    request_checksum_calculation="when_required", response_checksum_validation="when_required",
                    retries={"mode": "standard", "total_max_attempts": 6}, read_timeout=180)
    client = get_session().create_client("s3", endpoint_url=ENDPOINT, region_name="us-east-1", config=config,
                                         aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
                                         aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"])
    client.meta.events.register("before-sign.s3.PutObject", set_source)
    return client


def upload(directory: Path, client):
    require(directory.is_dir() and not directory.is_symlink(), "Missing or unsafe staging directory")
    objects, catalogs = [], set()
    for path in directory.rglob("*"):
        require(not path.is_symlink(), "Symlinks are not allowed")
        if path.is_dir():
            continue
        require(path.is_file(), "Invalid mirror file")
        key = path.relative_to(directory).as_posix()
        if key in CATALOGS:
            catalogs.add(key)
            continue
        if key.startswith("scores/"):
            score_path(key)
        else:
            require(re.fullmatch(r"ensembles/[0-9a-f]{64}\.(mid|json)", key), "Unexpected mirror object")
        objects.append(key)

    def put(key):
        immutable = key.startswith("ensembles/") and key not in CATALOGS
        with (directory / key).open("rb") as data:
            client.put_object(Bucket=BUCKET, Key=key, Body=data,
                              ContentType="audio/midi" if key.endswith(".mid") else "application/json; charset=utf-8",
                              CacheControl="public, max-age=31536000, immutable" if immutable else "no-cache")

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(put, objects))
    for key in CATALOGS:
        if key in catalogs:
            put(key)
    print(f"Uploaded {len(objects)} objects and {len(catalogs)} catalogs")


if __name__ == "__main__":
    try:
        upload(Path(sys.argv[1]), storage_client())
    except Exception as error:
        # Avoid logging server payloads, signed URLs or authentication details.
        response = getattr(error, "response", {})
        status = response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        detail = f" (HTTP {status})" if isinstance(status, int) else ""
        code = response.get("Error", {}).get("Code")
        if code in ("SlowDown", "RequestTimeout", "ServiceUnavailable", "AccessDenied", "IncompleteBody",
                    "SignatureDoesNotMatch", "EntityTooLarge", "QuotaExceeded"):
            detail += f" [{code}]"
        raise SystemExit(f"Mirror upload failed: {type(error).__name__}{detail}") from None
