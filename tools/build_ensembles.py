"""Build the independent ensemble catalog and validate immutable score objects."""
from __future__ import annotations

import argparse
from bisect import bisect_left
from collections import defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_scores import (ROOT, TOTAL_BYTES, bounded_number, require, shape,
                             strict_json, text_field)

OBJECT_LIMIT = 16 * 1024 * 1024
INDEX_LIMIT = 2 * 1024 * 1024
MAX_SONGS = 4096
MAX_NOTES = 100_000
MAX_TICK = 1 << 40
HASH = re.compile(r"[0-9a-f]{64}")
OBJECT = re.compile(r"[0-9a-f]{64}\.(json|mid)")
GAMES = {"genshin", "petit-planet", "delta-force"}
GENSHIN_INSTRUMENTS = {"auto", "genshin", "zither", "yuelvqin", "xielvjianqin"}


def integer(n, low, high):
    require(type(n) is int and low <= n <= high, f"Expected integer from {low} through {high}")
    return n


def label(s, length):
    text_field(s, length)
    require(not any(127 <= ord(c) <= 159 for c in s), "Control character in name")


def read_json(raw):
    require(not raw.startswith(b"\xef\xbb\xbf"), "Encode ensemble scores as UTF-8 without BOM")
    return strict_json(raw, OBJECT_LIMIT)


class MidiReader:
    """A bounded view of one Standard MIDI File or MTrk. Ignore metadata, never execute it."""
    def __init__(self, data):
        self.data = memoryview(data)
        self.cursor = 0

    def take(self, n):
        start = self.cursor
        self.cursor += n
        require(self.cursor <= len(self.data), "Truncated MIDI data")
        return self.data[start:self.cursor]

    def variable_length(self):
        n = 0
        for _ in range(4):
            b = self.take(1)[0]
            n = (n << 7) | (b & 127)
            if not b & 128:
                return n
        raise ValueError("Invalid MIDI variable-length value")

    def track(self, limit):
        notes = []
        held = defaultdict(deque)
        running = now = 0
        while self.cursor < len(self.data):
            now += self.variable_length()
            require(now <= MAX_TICK, "MIDI time out of range")
            status = self.take(1)[0]
            if status == 0xff:
                running = 0
                kind = self.take(1)[0]
                payload = self.take(self.variable_length())
                if kind == 0x2f:
                    require(not payload and self.cursor == len(self.data) and not any(held.values()),
                            "Invalid MIDI end-of-track or held note")
                    return sorted(notes)
                continue
            if status < 128:
                self.cursor -= 1
                status = running
            else:
                running = status
            require(128 <= status < 240, "Unsupported MIDI message or running status")
            event = status >> 4
            channel = status & 15
            data = self.take(1 if event in (12, 13) else 2)
            require(all(value < 128 for value in data), "Invalid MIDI event")
            if event not in (8, 9):
                continue
            require(channel != 9, "Percussion notes are not playable")
            key = (channel, data[0])
            if event == 9 and data[1]:
                require(limit > 0, "Too many MIDI notes")
                held[key].append(now)
                limit -= 1
            else:
                require(held[key], "Unpaired MIDI note")
                at = held[key].popleft()
                require(now > at, "Empty MIDI note")
                notes.append((at, now - at, data[0]))
        raise ValueError("Missing MIDI end-of-track")


def midi_tracks(raw):
    source = MidiReader(raw)
    require(source.take(8) == b"MThd\0\0\0\x06", "Invalid MIDI header")
    fmt, count, ppqn = struct.unpack(">HHH", source.take(6))
    require(fmt == 1 and 1 <= count <= 128 and 1 <= ppqn <= 32767, "Expected type 1 MIDI with PPQN timing")
    tracks, remaining = [], MAX_NOTES
    for _ in range(count):
        require(source.take(4) == b"MTrk", "Expected a MIDI track")
        track = MidiReader(source.take(int.from_bytes(source.take(4), "big"))).track(remaining)
        remaining -= len(track)
        tracks.append(track)
    require(source.cursor == len(raw), "Trailing MIDI bytes")
    return ppqn, tracks


def json_tracks(tracks):
    require(type(tracks) is list and 1 <= len(tracks) <= 128, "Expected 1 to 128 tracks")
    total = 0
    result = []
    for track in tracks:
        require(type(track) is list, "Expected a list of notes")
        total += len(track)
        require(total <= MAX_NOTES, "Too many source notes")
        notes = []
        for n in track:
            require(type(n) is list and len(n) == 3, "Expected [tick, length, pitch]")
            start = integer(n[0], 0, MAX_TICK - 1)
            notes.append((start, integer(n[1], 1, MAX_TICK - start), integer(n[2], 0, 127)))
        result.append(sorted(notes))
    return 480, result


def part_notes(part, sections, starts, ppqn, tracks, instruments):
    shape(part, ("name", "instrument", "segments"), ("name", "segments"))
    label(part["name"], 32)
    default = part.get("instrument", "auto")
    require(type(default) is str and default in instruments, "Unsupported instrument")
    segments = part["segments"]
    require(type(segments) is list and 1 <= len(segments) <= len(sections), "Invalid segment count")
    previous, previous_time, voices, total = 0, -1000, 0, 0
    for segment in segments:
        shape(segment, ("section", "source", "track", "offset", "enter", "exit", "transpose", "bpm", "instrument"),
              ("section", "track"))
        number = integer(segment["section"], previous + 1, len(sections))
        previous = number
        source = integer(segment.get("source", number), 1, len(sections))
        track = tracks[integer(segment["track"], 1, len(tracks)) - 1]
        instrument = segment.get("instrument", default)
        require(type(instrument) is str and instrument in instruments, "Unsupported segment instrument")
        dest = sections[number - 1]
        src = sections[source - 1]
        tempo = integer(segment.get("bpm", dest["bpm"]), 30, 300)
        transpose = integer(segment.get("transpose", 0), -24, 24)
        offset = segment.get("offset", 0)
        enter = segment.get("enter", 0)
        exit_at = segment.get("exit", dest["beats"])
        bounded_number(offset, 0, src["beats"])
        bounded_number(enter, 0, dest["beats"])
        bounded_number(exit_at, 0, dest["beats"])
        require(enter < exit_at and offset < src["beats"], "Empty segment window")
        source_start = (starts[source - 1][0] + offset) * ppqn
        source_end = starts[source][0] * ppqn
        scale = dest["bpm"] / tempo / ppqn
        quarter = round(60_000_000 / dest["bpm"]) / 1000
        base_ms = starts[number - 1][1]
        enter_ms = int(base_ms + enter * quarter + .5)
        exit_ms = int(base_ms + exit_at * quarter + .5)
        require(enter_ms < exit_ms, "Empty cue after rounding")
        before = total
        # Sorted note starts bound the cost even when sections reference the same track.
        for i in range(bisect_left(track, (source_start,)), len(track)):
            tick, length, pitch = track[i]
            beat = enter + (tick - source_start) * scale
            if tick >= source_end or beat >= exit_at:
                break
            stop = min(exit_at, enter + (min(tick + length, source_end) - source_start) * scale)
            pos = int(beat * 9600 + .5)
            require(pos < int(stop * 9600 + .5), "Note is too short after quantization")
            integer(pitch + transpose, 0, 127)
            total += 1
            require(total <= 30_000, "Too many notes in one part")
            at = base_ms + pos * quarter / 9600
            require(enter_ms <= int(at + .5) < exit_ms, "Note starts outside its cue")
            if abs(at - previous_time) < 1e-7:
                voices += 1
            else:
                require(at - previous_time >= 30 - 1e-7, "Distinct notes must be at least 30 ms apart")
                previous_time, voices = at, 1
            require(voices <= 8, "More than eight notes at once")
        require(total > before, "Segment produces no notes")
    return total


def validate_chart(chart, midi=None):
    common = ("format", "version", "title", "games", "sections", "parts")
    shape(chart, (*common, "midi", "tracks"), common)
    require(chart["format"] == "qinbridge.ensemble", "Unknown ensemble format")
    integer(chart["version"], 1, 1)
    label(chart["title"], 80)
    games = chart["games"]
    require(type(games) is list and 1 <= len(games) <= len(GAMES)
            and all(type(g) is str and g in GAMES for g in games) and len(set(games)) == len(games),
            "Unknown or duplicate games")
    sections, parts = chart["sections"], chart["parts"]
    require(type(sections) is list and 1 <= len(sections) <= 256, "Expected 1 to 256 sections")
    require(type(parts) is list and 2 <= len(parts) <= 40, "Expected 2 to 40 parts")
    starts = [(0, 0)]
    for section in sections:
        fields = ("name", "beats", "bpm")
        shape(section, fields, fields)
        label(section["name"], 32)
        beats = integer(section["beats"], 1, 512)
        tempo = integer(section["bpm"], 30, 300)
        start_beat, ms = starts[-1]
        starts.append((start_beat + beats, ms + beats * round(60_000_000 / tempo) / 1000))
    require(starts[-1][1] <= 7_200_000, "Ensemble exceeds two hours")
    require(("midi" in chart) != ("tracks" in chart), "Provide exactly one of midi or tracks")
    if "midi" in chart:
        require(midi is not None and sha256(midi).hexdigest() == chart["midi"], "Missing or mismatched MIDI")
        ppqn, tracks = midi_tracks(midi)
    else:
        require(midi is None, "Unexpected MIDI file")
        ppqn, tracks = json_tracks(chart["tracks"])
    instruments = GENSHIN_INSTRUMENTS if games == ["genshin"] else {"auto"}
    for part in parts:
        part_notes(part, sections, starts, ppqn, tracks, instruments)
    return {"title": chart["title"], "games": games, "parts": len(parts), "kind": "midi" if midi is not None else "json"}


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def catalog(objects):
    """Derive entries only from validated, hash-named data. Reject unreferenced MIDI."""
    require(len(objects) <= 2 * MAX_SONGS, "Too many ensemble files")
    referenced = set()
    total = 0
    for name, raw in objects.items():
        require(OBJECT.fullmatch(name), "Unexpected ensemble object path")
        require(0 < len(raw) <= OBJECT_LIMIT, "Invalid ensemble object size")
        require(sha256(raw).hexdigest() == name.split(".")[0], "Ensemble file name differs from SHA-256")
        total += len(raw)
    entries = []
    for name in sorted(objects):
        if name.endswith(".mid"):
            continue
        require(len(entries) < MAX_SONGS, "Too many ensembles")
        chart = read_json(objects[name])
        require(type(chart) is dict, "Expected an ensemble object")
        midi = None
        if "midi" in chart:
            ref = chart["midi"]
            require(type(ref) is str and HASH.fullmatch(ref), "Expected a MIDI SHA-256")
            key = ref + ".mid"
            require(key in objects, "Missing MIDI object")
            midi = objects[key]
            if key in referenced:
                total += len(midi)
            referenced.add(key)
        require(total <= TOTAL_BYTES, "Ensemble inputs exceed total byte budget")
        try:
            entries.append(dict(validate_chart(chart, midi), sha256=name[:-5]))
        except ValueError as error:
            raise ValueError(name + ": " + str(error)) from error
    require(len(entries) + len(referenced) == len(objects), "Unreferenced MIDI file")
    data = encode({"format": "qinbridge.ensembles", "version": 1, "scores": entries})
    require(len(data) <= INDEX_LIMIT, "Ensemble catalog is too large")
    return data


def validate_snapshot(entries, read_blob, maximum):
    """Validate only names, lengths and immutable blobs from the proposed Git tree."""
    items = {p.removeprefix("ensembles/"): entry for p, entry in entries.items() if p.startswith("ensembles/")}
    if not items:
        return 0
    require(len(items) <= 2 * MAX_SONGS + 1 and "catalog.json" in items, "Invalid ensemble catalog tree")
    total = 0
    for name, (mode, kind, _, size) in items.items():
        require(mode == "100644" and kind == "blob", "Ensemble objects must be regular files")
        require(name == "catalog.json" or OBJECT.fullmatch(name), "Invalid ensemble path")
        require(0 < size <= (INDEX_LIMIT if name == "catalog.json" else OBJECT_LIMIT), "Invalid ensemble file size")
        total += size
    require(total <= maximum, "Ensembles exceed repository byte budget")
    expected = catalog({name: read_blob(item[2]) for name, item in items.items() if name != "catalog.json"})
    require(read_blob(items["catalog.json"][2]) == expected, "Stale ensemble catalog. Run tools/build_ensembles.py")
    return total


def bounded_file(path, limit=OBJECT_LIMIT):
    require(not path.is_symlink() and path.is_file(), "Ensemble inputs must be regular files")
    size = path.stat().st_size
    require(0 < size <= limit, "Invalid ensemble file size")
    with path.open("rb") as f:
        data = f.read(size + 1)
    require(len(data) == size, "Ensemble object changed while reading")
    return data


def payload(source, *, check=True, maximum=TOTAL_BYTES):
    folder = source / "ensembles"
    require(not source.is_symlink() and not folder.is_symlink(), "Ensemble symlinks are not allowed")
    if not folder.exists():
        return {}
    objects = {}
    for path in folder.iterdir():
        if path.name == "catalog.json":
            require(not path.is_symlink() and path.is_file(), "Invalid catalog path")
            continue
        require(len(objects) < 2 * MAX_SONGS and OBJECT.fullmatch(path.name), "Unexpected ensemble object")
        objects[path.name] = bounded_file(path, min(maximum, OBJECT_LIMIT))
        maximum -= len(objects[path.name])
    expected = catalog(objects)
    require(len(expected) <= maximum, "Ensemble catalog exceeds byte budget")
    if check:
        require(bounded_file(folder / "catalog.json", INDEX_LIMIT) == expected,
                "Stale ensemble catalog. Run tools/build_ensembles.py")
    objects["catalog.json"] = expected
    return objects


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Verify the catalog without writing anything")
    mode.add_argument("--add", type=Path, help="Add a new arrangement as a hash-named file")
    parser.add_argument("--midi", type=Path, help="Bind a Standard MIDI File when adding an arrangement")
    args = parser.parse_args()
    if args.midi and not args.add:
        parser.error("--midi requires --add")
    folder = ROOT / "ensembles"
    result = payload(ROOT, check=args.check)
    require(result, "Missing ensembles directory")
    if args.add:
        del result["catalog.json"]
        chart = read_json(bounded_file(args.add))
        require(type(chart) is dict, "Expected an ensemble object")
        additions = {}
        if args.midi:
            midi = bounded_file(args.midi)
            ref = sha256(midi).hexdigest()
            require(chart.get("midi", ref) == ref, "MIDI hash does not match the arrangement")
            chart["midi"] = ref
            additions[ref + ".mid"] = midi
        raw = encode(chart)
        additions[sha256(raw).hexdigest() + ".json"] = raw
        updated = catalog(result | additions)
        for name, data in additions.items():
            if name not in result:
                with (folder / name).open("xb") as out:
                    out.write(data)
        result["catalog.json"] = updated
    if not args.check:
        index = folder / "catalog.json"
        if not index.exists() or index.stat().st_size > INDEX_LIMIT or index.read_bytes() != result["catalog.json"]:
            index.write_bytes(result["catalog.json"])
    print(f"Validated {len(json.loads(result['catalog.json'])['scores'])} ensembles")


if __name__ == "__main__":
    main()
