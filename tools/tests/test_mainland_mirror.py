from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_mainland_mirror as mirror
from build_mainland_mirror import build, verify


def sample(title, language="zh-CN"):
    return json.dumps({"format": "qinbridge.score", "releases": "text", "game": "yuanshen", "language": language, "title": title,
                       "sourceUrl": "https://example.com/original", "scoreText": "(AS) D",
                       "settings": {}}, ensure_ascii=False).encode("utf-8")


class MainlandMirrorTests(unittest.TestCase):
    def test_incremental_upload_and_strict_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "scores/sky"
            folder.mkdir(parents=True)
            for name in ("A", "Z", "b", "中文 #1"):
                (folder / (name + ".qinscore")).write_bytes(sample(name).replace(b"yuanshen", b"sky"))
            output, changes = root / "payload", root / "changes"
            self.assertEqual(4, build(root, output))
            entries = json.loads((output / "catalog.json").read_bytes())["scores"]
            paths = ["catalog.json"] + [e["file"] for e in entries]
            self.assertEqual(sorted(paths), paths)
            url = "https://example.com/root/"
            remote = {"/root/" + quote(path): (output / path).read_bytes() for path in paths}
            requests = []

            class Connection:
                def __init__(self, host, port, timeout):
                    self.closed = False

                def request(self, method, path, headers):
                    self.path = path
                    requests.append(path)

                def getresponse(self):
                    result = BytesIO(remote.get(self.path, b""))
                    result.status = 200 if self.path in remote else 404
                    result.isclosed = lambda: True
                    return result

                def close(self):
                    self.closed = True

            with patch.object(mirror, "HTTPSConnection", side_effect=Connection) as connections, patch.object(mirror, "WORKERS", 2):
                self.assertEqual(4, verify(output, url, stage_changes=changes))
                self.assertFalse(changes.exists())
                self.assertCountEqual(remote, requests)
                self.assertEqual(2, connections.call_count)
                missing, edited = paths[1:3]
                remote.pop("/root/" + missing)
                remote["/root/" + edited] = b"x" * (output / edited).stat().st_size
                remote["/root/catalog.json"] = b"stale"
                verify(output, url, stage_changes=changes)
                self.assertEqual({"catalog.json", missing, edited},
                                 {p.relative_to(changes).as_posix() for p in changes.rglob("*") if p.is_file()})
                with self.assertRaisesRegex(ValueError, "differs"):
                    verify(output, url)
                for p in ("catalog.json", missing, edited):
                    remote["/root/" + p] = (changes / p).read_bytes()
                self.assertEqual(4, verify(output, url))
                with self.assertRaisesRegex(ValueError, "fresh"):
                    verify(output, url, stage_changes=changes)

    def test_referer_is_limited_to_official_https_roots(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(mirror, "HTTPSConnection") as factory:
            output = Path(tmp) / "payload"
            folder = Path(tmp) / "scores/genshin"
            folder.mkdir(parents=True)
            (folder / "score.qinscore").write_bytes(sample("Score"))
            build(Path(tmp), output)
            official = "https://objectstorage-download.dzxh-tx.cn/"
            connection = factory.return_value
            response = connection.getresponse.return_value.__enter__.return_value
            response.status = 404
            storage = "https://qinbridge-scores-cn.cn-nb1.rains3.com/"
            allowed = (official, official.upper().rstrip("/") + ":443/", storage)
            other = ("https://example.com/", official.rstrip("/") + ".example.com/",
                     official.rstrip("/") + ":8443/", official + "other/", storage + "other/")
            for i, url in enumerate(allowed + other):
                connection.request.reset_mock()
                verify(output, url, stage_changes=Path(tmp) / str(i))
                self.assertEqual(2, connection.request.call_count)
                for call in connection.request.call_args_list:
                    self.assertEqual(official if url in allowed else None, call.kwargs["headers"].get("Referer"))
            for status in (302, 403):
                response.status = status
                changes = Path(tmp) / "blocked"
                with self.assertRaisesRegex(ValueError, f"HTTP {status}"):
                    verify(output, official, stage_changes=changes)
                self.assertFalse(changes.exists())

    def test_transient_retries_are_bounded_and_errors_never_stage_uploads(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(mirror, "HTTPSConnection") as factory, patch.object(mirror.time, "sleep") as sleep:
            output, changes = Path(tmp) / "payload", Path(tmp) / "changes"
            build(Path(tmp), output)
            url = "https://example.com/"
            connection = factory.return_value
            response = connection.getresponse.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = (output / "catalog.json").read_bytes()
            connection.request.side_effect = [TimeoutError(), ConnectionResetError(), None]
            self.assertEqual(0, verify(output, url))
            self.assertEqual(2, sleep.call_count)
            connection.request.side_effect = None
            for status, attempts in ((503, 3), (429, 3), (403, 1), (302, 1)):
                connection.request.reset_mock()
                response.status = status
                with self.assertRaises((OSError, ValueError)):
                    verify(output, url, stage_changes=changes)
                self.assertEqual(attempts, connection.request.call_count)
                self.assertFalse(changes.exists())
            for bad in ("http://example.com/", "https://a@example.com/", "https://example.com/?query"):
                with self.assertRaisesRegex(ValueError, "HTTPS"):
                    verify(output, bad)

    def test_only_chinese_scores_and_generated_catalog_are_published(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "repository"
            chinese = root / "scores" / "genshin"
            chinese.mkdir(parents=True)
            raw = sample("中文曲谱")
            (chinese / "中文 #1.qinscore").write_bytes(raw)
            (chinese / "中文 #1.source.json").write_text('{"author":"Source author"}')
            english = chinese
            (english / "English.qinscore").write_bytes(sample("English", "en-US"))
            (root / "README.md").write_text("Repository source notes")
            (root / "catalog.json").write_text("Stale bilingual catalog must not be copied")
            output = Path(temporary) / "output"
            self.assertEqual(1, build(root, output))
            self.assertEqual({"catalog.json", "scores/genshin/中文 #1.qinscore"},
                             {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()})
            self.assertEqual(raw, (output / "scores/genshin/中文 #1.qinscore").read_bytes())
            self.assertEqual([{"id": "scores/genshin/中文 #1.qinscore", "title": "中文曲谱",
                               "file": "scores/genshin/中文 #1.qinscore", "language": "zh-CN", "game": ["genshin"]}],
                             json.loads((output / "catalog.json").read_bytes())["scores"])

    def test_mirror_catalog_is_compact_utf8_without_changing_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "scores/genshin"
            folder.mkdir(parents=True)
            title = "标题  A, B: C"
            (folder / "song.qinscore").write_bytes(sample(title))
            build(root, root / "payload")
            raw = (root / "payload/catalog.json").read_bytes()
            self.assertEqual([title], [item["title"] for item in json.loads(raw)["scores"]])
            self.assertIn(title.encode("utf-8"), raw)
            self.assertEqual(1, raw.count(b"\n"))
            self.assertTrue(raw.startswith(b'{"format":"qinbridge.catalog","version":1,"scores":['))

    def test_invalid_score_leaves_no_uploadable_payload(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            scores = root / "scores" / "genshin"
            scores.mkdir(parents=True)
            (scores / "a-valid.qinscore").write_bytes(sample("Valid"))
            (scores / "z-invalid.qinscore").write_text("not a score")
            output = root / "payload"
            with self.assertRaises(ValueError):
                build(root, output)
            self.assertFalse(output.exists())

    def test_removed_scores_disappear_from_the_catalog_and_existing_staging_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "payload"
            self.assertEqual(0, build(root, output))
            self.assertEqual([], json.loads((output / "catalog.json").read_bytes())["scores"])
            with self.assertRaisesRegex(ValueError, "must not exist"):
                build(root, output)


if __name__ == "__main__":
    unittest.main()
