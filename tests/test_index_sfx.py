import json
import wave

from engine.audio import index_sfx


def test_scan_nested_audio_and_reopen_manifest(tmp_path):
    folder = tmp_path / "nested"
    folder.mkdir()
    for name in ("whoosh.WAV", "zzzz.wav"):
        with wave.open(str(folder / name), "wb") as stream:
            stream.setparams((1, 2, 8000, 0, "NONE", ""))
            stream.writeframes(bytes(4000))
    (folder / "skip.txt").write_text("not audio")
    output = tmp_path / "results" / "manifest.json"

    data = index_sfx.scan_and_build_manifest([tmp_path], output)
    assert data["total_files_scanned"] == 2
    (entry,) = data["categories"]["whip_whoosh"]["files"]
    assert entry["name"] == "whoosh.WAV"
    assert entry["sample_rate"] == 8000
    assert entry["channels"] == 1
    assert entry["duration"] == 0.25
    assert [item["name"] for item in data["unmatched_files"]] == ["zzzz.wav"]
    assert json.loads(output.read_text(encoding="utf-8")) == data


def test_missing_directory_and_failed_probe(tmp_path, monkeypatch):
    output = tmp_path / "manifest.json"
    empty = index_sfx.scan_and_build_manifest([tmp_path / "missing"], output)
    assert empty["total_files_scanned"] == 0
    (tmp_path / "whoosh.mp3").write_bytes(b"invalid")
    monkeypatch.setattr(index_sfx, "probe_audio_file", lambda path: None)
    data = index_sfx.scan_and_build_manifest([tmp_path], output)
    assert data["total_files_scanned"] == 1
    assert data["unmatched_files"] == []
    assert all(not group["files"] for group in data["categories"].values())
