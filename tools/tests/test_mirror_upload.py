from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import upload_mainland_mirror as mirror


class MirrorUploadTests(unittest.TestCase):
    def test_source_is_bound_to_the_storage_endpoint(self):
        prefix = "https://cn-nb1.rains3.com/qinbridge-scores-cn/"
        for key in ("catalog.json", "scores/genshin/test.qinscore", "ensembles/catalog.json"):
            request = SimpleNamespace(method="PUT", url=prefix + key, headers={})
            mirror.set_source(request)
            self.assertEqual("https://objectstorage-download.dzxh-tx.cn/", request.headers["Referer"])
        for url in (prefix.replace("https:", "http:"), prefix.replace(".com/", ".com.example.org/"),
                    prefix.replace("-cn/", "-other/")):
            request = SimpleNamespace(method="PUT", url=url, headers={})
            with self.assertRaises(ValueError):
                mirror.set_source(request)
            self.assertFalse(request.headers)

    def test_objects_finish_before_catalogs_and_keep_content_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            keys = ["catalog.json", "ensembles/catalog.json", "scores/sky/中文 #1.qinscore",
                    "ensembles/" + "a" * 64 + ".mid", "ensembles/" + "b" * 64 + ".json"]
            for key in keys:
                (root / key).parent.mkdir(parents=True, exist_ok=True)
                (root / key).write_bytes(key.encode())
            sent = []

            def record(**request):
                key = request["Key"]
                self.assertEqual("qinbridge-scores-cn", request["Bucket"])
                self.assertEqual(key.encode(), request["Body"].read())
                self.assertEqual(key.endswith(".mid"), request["ContentType"] == "audio/midi")
                self.assertEqual(key in keys[3:], "immutable" in request["CacheControl"])
                sent.append(key)

            mirror.upload(root, SimpleNamespace(put_object=record))
            self.assertCountEqual(keys[2:], sent[:-2])
            self.assertEqual(["ensembles/catalog.json", "catalog.json"], sent[-2:])

    def test_failed_or_unexpected_object_prevents_catalog_upload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "catalog.json").write_bytes(b"{}")
            (root / "scores/sky").mkdir(parents=True)
            (root / "scores/sky/a.qinscore").write_bytes(b"{}")
            client = Mock()
            client.put_object.side_effect = OSError("storage unavailable")
            with self.assertRaises(OSError):
                mirror.upload(root, client)
            self.assertEqual(["scores/sky/a.qinscore"], [c.kwargs["Key"] for c in client.put_object.call_args_list])
            client.reset_mock()
            (root / "scores/sky/a.source.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                mirror.upload(root, client)
            client.put_object.assert_not_called()
