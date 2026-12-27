import copy
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_ensembles as library
import build_mainland_mirror as mirror
import validate_scores as validator


def score():
    return {
        "format": "qinbridge.ensemble", "version": 1, "title": "练习",
        "games": ["genshin"],
        "sections": [{"name": "呼", "beats": 4, "bpm": 96}, {"name": "应", "beats": 4, "bpm": 120}],
        "parts": [
            {"name": "高音", "segments": [{"section": 1, "track": 1, "exit": 2.5}]},
            {"name": "低音", "segments": [{"section": 2, "track": 1, "source": 1, "enter": 1.5,
                                         "offset": 1, "bpm": 144, "transpose": -12, "instrument": "zither"}]},
        ],
        "tracks": [[[0, 240, 60], [480, 360, 64], [960, 300, 67]]],
    }


def midi(body):
    return b"MThd" + struct.pack(">IHHH", 6, 1, 1, 480) + b"MTrk" + struct.pack(">I", len(body)) + body


def objects(chart, smf=None):
    data = {}
    if smf is not None:
        ref = sha256(smf).hexdigest()
        data[ref + ".mid"] = smf
        chart = {**chart, "midi": ref}
        chart.pop("tracks")
    raw = library.encode(chart)
    data[sha256(raw).hexdigest() + ".json"] = raw
    return data


class EnsembleTests(unittest.TestCase):
    def test_shipped_arrangements_and_independent_limit(self):
        files = library.payload(library.ROOT)
        catalog = json.loads(files["catalog.json"])
        self.assertEqual("qinbridge.ensembles", catalog["format"])
        self.assertIn(("midi", 2), [(e["kind"], e["parts"]) for e in catalog["scores"]])
        self.assertIn(("json", 3), [(e["kind"], e["parts"]) for e in catalog["scores"]])
        self.assertEqual(4 << 20, validator.SCORE_BYTES)
        self.assertEqual(16 << 20, library.OBJECT_LIMIT)
        self.assertEqual(2 << 20, library.INDEX_LIMIT)

    def test_independent_tempo_offset_entry_exit_and_parts(self):
        song = score()
        self.assertEqual("json", library.validate_chart(song)["kind"])
        first = song["parts"][0]
        first["segments"][0]["exit"] = 2
        self.assertEqual(2, library.part_notes(first, song["sections"], [(0, 0), (4, 2500), (8, 4500)],
                                               480, library.json_tracks(song["tracks"])[1], {"auto"}))
        song["parts"] = [dict(copy.deepcopy(first), name=str(i)) for i in range(40)]
        self.assertEqual(40, library.validate_chart(song)["parts"])
        song["parts"].append(first)
        with self.assertRaises(ValueError):
            library.validate_chart(song)

    def test_invalid_or_empty_cues_never_enter_catalog(self):
        for key, value in (("bpm", True), ("bpm", 29), ("bpm", 301), ("bpm", 72.5),
                           ("track", 2), ("source", 2), ("source", 0), ("section", -1),
                           ("enter", 3), ("exit", 5), ("enter", 0.0001), ("offset", 3), ("offset", 4),
                           ("instrument", "remote"), ("transpose", 25), ("url", "https://example.invalid/")):
            song = score()
            if key == "enter" and value == 0.0001:
                song["parts"][0]["segments"][0]["exit"] = value
            song["parts"][0]["segments"][0][key] = value
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                library.catalog(objects(song))
        song = score()
        song["parts"][0]["segments"] *= 2
        with self.assertRaises(ValueError):
            library.catalog(objects(song))
        for key, value in (("version", True), ("script", "ignored"), ("title", "\u202ehidden"),
                           ("games", ["petit-planet"]), ("games", ["genshin", "genshin"]),
                           ("games", ["custom"]), ("tracks", [[[0, 0, 60]]]), ("tracks", [[[0, 480, 128]]]),
                           ("tracks", [[[0, 120, 60], [1, 120, 64]]]), ("tracks", [[[0, 120, 60]] * 9]),
                           ("midi", "../anything.mid"), ("midi", "0" * 64)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                library.catalog(objects({**score(), key: value}))
        with self.assertRaises(ValueError):
            library.read_json(b'{"a":1,"a":2}')

    def test_midi_status_pairing_length_and_format(self):
        eot = b"\0\xff\x2f\0"
        body = b"\0\x90\x3c\x46\x81\x70\x3c\0\x81\x70\x40\x4a\x81\x70\x80\x40\0"
        raw = midi(body + eot)
        self.assertEqual((480, [[(0, 240, 60), (480, 240, 64)]]), library.midi_tracks(raw))
        data = objects(score(), raw)
        self.assertEqual("midi", json.loads(library.catalog(data))["scores"][0]["kind"])
        for bad in (b"", raw[:-1], raw + b".", raw[:12] + b"\x80" + raw[13:], midi(body),
                    midi(b"\0\x90\x3c\x46" + eot), midi(b"\0\x80\x3c\0" + eot),
                    midi(b"\0\xff\x01\x7f" + eot), midi(b"\0\x99\x3c\x46" + eot),
                    midi(b"\0\xf0\x01\0" + eot), midi(b"\xff\xff\xff\xff" + eot)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                library.catalog(objects(score(), bad))

    def test_hash_paths_and_midi_binding(self):
        data = objects(score())
        name = next(iter(data))
        raw = midi(b"\0\xff\x2f\0")
        for bad in ({name: data[name] + b" "}, {"../" + name: data[name]}, {name.upper(): data[name]},
                    {sha256(raw).hexdigest() + ".mid": raw}, {name: b"x" * (library.OBJECT_LIMIT + 1)}):
            with self.assertRaises(ValueError):
                library.catalog(bad)

    def test_immutable_gate_keeps_ensemble_changes_under_manual_review(self):
        data = objects(score())
        data["catalog.json"] = library.catalog(data)
        solo = {"catalog.json": b'{"format":"qinbridge.catalog","version":1,"scores":[]}'}
        records = {"head": {**solo, **{"ensembles/" + name: raw for name, raw in data.items()}}, "base": solo}
        head = records["head"]
        def tree(ref, root):
            return {name: ("100644", "blob", name, len(raw)) for name, raw in records[ref].items()}
        with patch.object(validator, "tree", tree), patch.object(validator, "git", lambda op, mode, oid, root: head[oid]):
            self.assertFalse(validator.validate_repository("head", "base", workers=1)["data_only"])
            head["ensembles/catalog.json"] = b"{}"
            with self.assertRaisesRegex(ValueError, "Stale"):
                validator.validate_repository("head", workers=1)
        with self.assertRaisesRegex(ValueError, "regular"):
            library.validate_snapshot({"ensembles/catalog.json": ("120000", "blob", "bad", 10)},
                                      lambda _: self.fail("Symlink read"), 100)
        with self.assertRaisesRegex(ValueError, "budget"):
            library.validate_snapshot(tree("head", None), lambda _: self.fail("Oversized blob read"), 1)

    def test_mirror_includes_only_validated_ensemble_files_and_stages_differences(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "ensembles"
            folder.mkdir()
            smf = midi(b"\0\x90\x3c\x46\x83\x60\x80\x3c\0\0\x90\x40\x42\x81\x70\x40\0\0\xff\x2f\0")
            data = objects(score(), smf)
            data["catalog.json"] = library.catalog(data)
            for path, raw in data.items():
                (folder / path).write_bytes(raw)
            output, changes = root / "payload", root / "changes"
            self.assertEqual(0, mirror.build(root, output))
            self.assertEqual(data, library.payload(output))
            with patch.object(mirror, "HTTPSConnection"), patch.object(
                    mirror, "matches", side_effect=lambda c, path, raw, headers:
                    not path.endswith((".mid", "/ensembles/catalog.json"))) as compare:
                root_url = "https://objectstorage-download.dzxh-tx.cn/"
                mirror.verify(output, root_url, stage_changes=changes)
                for call in compare.call_args_list:
                    self.assertEqual(root_url, call.args[3]["Referer"])
                self.assertEqual({"catalog.json", sha256(smf).hexdigest() + ".mid"},
                                 {p.name for p in (changes / "ensembles").iterdir()})
            (folder / "catalog.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "Stale"):
                mirror.build(root, root / "invalid")
            self.assertFalse((root / "invalid").exists())


if __name__ == "__main__":
    unittest.main()
