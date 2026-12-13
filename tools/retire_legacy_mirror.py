"""One-time migration of the verified Chinese catalog. Only remove exact historical Git blobs."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import urlopen

BASE = "5caa7ff1b509359105d8ff653a43a921e7564095"
CATALOG = "0ae09c4624fcf2994f887c27ed939e679883fdc0f2139ce3c29aae9e88dfe1a5"
ROOT = "https://qinbridge-scores-cn.cn-nb1.rains3.com/"


def history():
    changes = subprocess.check_output(["git", "-c", "core.quotePath=false", "log", "--no-renames",
        "--diff-filter=AM", "--pretty=format:", "--raw", "--no-abbrev", BASE, "--", "scores/zh-CN/*.qinscore"])
    known = {}
    for line in changes.decode().splitlines():
        if not line:
            continue
        fields, path = line.split("\t", 1)
        if not path.startswith("scores/zh-CN/") or path.count("/") != 2 or not path.endswith(".qinscore"):
            raise ValueError("Unexpected legacy path")
        known.setdefault(path, set()).add(fields.split()[3])
    if len(known) != 46:
        raise ValueError("Incomplete history")
    return known


def read(path):
    try:
        with urlopen(ROOT + quote(path), timeout=20) as response:
            return response.read(4 * 1024 * 1024 + 1)
    except HTTPError as error:
        if error.code not in (403, 404):
            raise
        return None


def matches(data, hashes):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() in hashes


if __name__ == "__main__":
    if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != CATALOG:
        sys.exit(0)
    if hashlib.sha256(read("catalog.json") or b"").hexdigest() != CATALOG:
        raise ValueError("New catalog is not live")
    removed = 0
    for path, hashes in history().items():
        data = read(path)
        if data is None:
            continue
        if not matches(data, hashes):
            raise ValueError("Unrecognized object, keeping " + path)
        subprocess.run(["aws", "--endpoint-url", "https://cn-nb1.rains3.com", "s3api", "delete-object",
                        "--bucket", "qinbridge-scores-cn", "--key", path], check=True, env=dict(os.environ, AWS_MAX_ATTEMPTS="1"))
        if read(path) is not None:
            raise ValueError("Legacy object still visible: " + path)
        removed += 1
    print(f"Retired {removed} historical objects")
