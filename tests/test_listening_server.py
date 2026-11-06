"""Tests for the MUSA human listening evaluation server and analysis pipeline."""
import json
from pathlib import Path
import pytest
from starlette.testclient import TestClient

from musa.evaluation.web.server import create_app


@pytest.fixture
def dummy_trials(tmp_path: Path):
    """Create a temporary listening trials suite and dummy audio files for tests."""
    audio_dir = tmp_path / "audio"
    audio_dir.mkdir(parents=True)
    wav1 = audio_dir / "sample1.wav"
    wav2 = audio_dir / "sample2.wav"
    wav3 = audio_dir / "sample3.wav"

    # Minimal valid RIFF/WAV byte structure
    dummy_wav_bytes = b"RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00D\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00"
    for w in (wav1, wav2, wav3):
        w.write_bytes(dummy_wav_bytes)

    trials_content = {
        "version": "1.0.0",
        "name": "test-listening-trials",
        "trials": [
            {
                "query_id": "test-listen-01",
                "category": "test-acoustic",
                "description": "Test acoustic loop",
                "prompt": "Test acoustic loop prompt",
                "constraints": {"role": "drums", "bpm": 120.0},
                "candidates": {
                    "A": {
                        "sample_id": "fsld:1001",
                        "audio_path": "audio/sample1.wav",
                        "labels": {"role": "drums", "bpm": 120.0, "key": None},
                        "score": 0.45,
                    },
                    "B": {
                        "sample_id": "fsld:1002",
                        "audio_path": "audio/sample2.wav",
                        "labels": {"role": "drums", "bpm": 120.0, "key": None},
                        "score": None,
                    },
                    "D": {
                        "sample_id": "fsld:1003",
                        "audio_path": "audio/sample3.wav",
                        "labels": {"role": "drums", "bpm": 120.0, "key": None},
                        "score": 0.032,
                    },
                },
            }
        ],
    }

    trials_file = tmp_path / "listening_trials.json"
    trials_file.write_text(json.dumps(trials_content, indent=2))
    output_dir = tmp_path / "output_sessions"
    output_dir.mkdir(parents=True)

    return {
        "trials_file": trials_file,
        "audio_root": tmp_path,
        "output_dir": output_dir,
    }


def test_health_check(dummy_trials):
    app = create_app(
        trials_path=dummy_trials["trials_file"],
        audio_root=dummy_trials["audio_root"],
        output_dir=dummy_trials["output_dir"],
    )
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["trials_count"] == 1


def test_double_blind_session_generation(dummy_trials):
    app = create_app(
        trials_path=dummy_trials["trials_file"],
        audio_root=dummy_trials["audio_root"],
        output_dir=dummy_trials["output_dir"],
    )
    client = TestClient(app)

    resp = client.get("/api/session?evaluator_id=evaluator-alice")
    assert resp.status_code == 200
    data = resp.json()

    session_id = data["session_id"]
    assert session_id
    assert data["evaluator_id"] == "evaluator-alice"
    assert data["total_trials"] == 1

    trial = data["trials"][0]
    assert trial["query_id"] == "test-listen-01"
    assert len(trial["candidates"]) == 3

    # CRITICAL: Verify candidate blinding does NOT leak config letters or raw sample IDs
    cids = []
    labels = []
    for c in trial["candidates"]:
        cid = c["candidate_id"]
        cids.append(cid)
        labels.append(c["label"])
        assert cid in ("c1", "c2", "c3")
        assert "A" not in cid and "B" not in cid and "D" not in cid
        assert "score" not in c
        assert "sample_id" not in c
        assert "configuration" not in c
        assert c["audio_url"].startswith("/audio/")

    assert sorted(cids) == ["c1", "c2", "c3"]
    assert sorted(labels) == ["Candidate 1", "Candidate 2", "Candidate 3"]

    # Verify unblinding key saved securely on disk
    unblind_file = dummy_trials["output_dir"] / ".sessions" / f"{session_id}.unblind.json"
    assert unblind_file.is_file()
    unblind_data = json.loads(unblind_file.read_text())
    assert unblind_data["session_id"] == session_id
    assert "test-listen-01" in unblind_data["unblinding"]


def test_audio_streaming_and_traversal_protection(dummy_trials):
    app = create_app(
        trials_path=dummy_trials["trials_file"],
        audio_root=dummy_trials["audio_root"],
        output_dir=dummy_trials["output_dir"],
    )
    client = TestClient(app)

    # 1. Normal audio file retrieval
    resp = client.get("/audio/audio/sample1.wav")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "audio/wav"
    assert resp.headers["accept-ranges"] == "bytes"

    # 2. HTTP 206 Partial Content range request
    resp_range = client.get("/audio/audio/sample1.wav", headers={"Range": "bytes=0-15"})
    assert resp_range.status_code == 206
    assert len(resp_range.content) == 16

    # 3. Path traversal rejection
    resp_traversal = client.get("/audio/../../../../etc/passwd")
    assert resp_traversal.status_code in (403, 404)

    # 4. Nonexistent audio file
    resp_missing = client.get("/audio/audio/nonexistent.wav")
    assert resp_missing.status_code == 404


def test_session_submission_and_unblinding(dummy_trials):
    app = create_app(
        trials_path=dummy_trials["trials_file"],
        audio_root=dummy_trials["audio_root"],
        output_dir=dummy_trials["output_dir"],
    )
    client = TestClient(app)

    # Start session
    init_resp = client.get("/api/session?evaluator_id=evaluator-bob")
    session_data = init_resp.json()
    session_id = session_data["session_id"]
    trial = session_data["trials"][0]

    # Create submission ratings
    sub_payload = {
        "session_id": session_id,
        "evaluator_id": "evaluator-bob",
        "notes": "Excellent session",
        "trials": [
            {
                "query_id": "test-listen-01",
                "ratings": {
                    "c1": {"semantic_match": 4, "musical_fit": 5, "production_usability": 4},
                    "c2": {"semantic_match": 2, "musical_fit": 4, "production_usability": 5},
                    "c3": {"semantic_match": 5, "musical_fit": 5, "production_usability": 5},
                },
                "preferred_candidate": "c3",
                "comment": "Candidate 3 was the most punchy and on point",
            }
        ],
    }

    sub_resp = client.post("/api/submit", json=sub_payload)
    assert sub_resp.status_code == 200
    res_data = sub_resp.json()
    assert res_data["status"] == "success"
    assert res_data["trials_recorded"] == 1

    # Verify atomic output file written
    session_out_file = dummy_trials["output_dir"] / f"{session_id}.json"
    assert session_out_file.is_file()
    out_record = json.loads(session_out_file.read_text())
    assert out_record["session_id"] == session_id
    assert out_record["evaluator_id"] == "evaluator-bob"

    recorded_trial = out_record["trials"][0]
    # Check that ratings were unblinded back to configurations A, B, and D
    assert set(recorded_trial["ratings"].keys()) == {"A", "B", "D"}
    for conf in ("A", "B", "D"):
        r = recorded_trial["ratings"][conf]
        assert 1 <= r["semantic_match"] <= 5
        assert 1 <= r["musical_fit"] <= 5
        assert 1 <= r["production_usability"] <= 5
        assert r["sample_id"].startswith("fsld:")

    assert recorded_trial["preferred_configuration"] in ("A", "B", "D")
    assert recorded_trial["preferred_sample_id"].startswith("fsld:")


def test_submission_schema_validation(dummy_trials):
    app = create_app(
        trials_path=dummy_trials["trials_file"],
        audio_root=dummy_trials["audio_root"],
        output_dir=dummy_trials["output_dir"],
    )
    client = TestClient(app)

    # Missing session
    bad_resp = client.post(
        "/api/submit",
        json={
            "session_id": "nonexistent-session",
            "evaluator_id": "tester",
            "trials": [],
        },
    )
    assert bad_resp.status_code == 404

    # Out of range rating (e.g. 6 on 1-5 scale)
    init_resp = client.get("/api/session")
    sess_id = init_resp.json()["session_id"]

    out_of_bound_resp = client.post(
        "/api/submit",
        json={
            "session_id": sess_id,
            "evaluator_id": "tester",
            "trials": [
                {
                    "query_id": "test-listen-01",
                    "ratings": {
                        "c1": {"semantic_match": 6, "musical_fit": 5, "production_usability": 4},
                    },
                    "preferred_candidate": "c1",
                }
            ],
        },
    )
    assert out_of_bound_resp.status_code == 422


def test_analyze_listening_results_script(dummy_trials, monkeypatch, capsys):
    from scripts.analyze_listening_results import main as analyze_main

    # Populate dummy session file in output_dir
    session_data = {
        "session_id": "session-1234",
        "evaluator_id": "evaluator-test",
        "trials": [
            {
                "query_id": "test-listen-01",
                "category": "test-acoustic",
                "ratings": {
                    "A": {"semantic_match": 4, "musical_fit": 2, "production_usability": 4},
                    "B": {"semantic_match": 2, "musical_fit": 5, "production_usability": 3},
                    "D": {"semantic_match": 5, "musical_fit": 5, "production_usability": 5},
                },
                "preferred_configuration": "D",
            }
        ],
    }
    sf = dummy_trials["output_dir"] / "session-1234.json"
    sf.write_text(json.dumps(session_data))

    report_path = dummy_trials["output_dir"] / "report.md"
    monkeypatch.setattr(
        "sys.argv",
        [
            "analyze_listening_results.py",
            "--sessions-dir",
            str(dummy_trials["output_dir"]),
            "--output-report",
            str(report_path),
            "--format",
            "markdown",
        ],
    )
    code = analyze_main()
    assert code == 0
    assert report_path.is_file()
    content = report_path.read_text()
    assert "MUSA Double-Blind Listening Evaluation Analysis" in content
    assert "Config D" in content
    assert "100.0% (1/1)" in content

