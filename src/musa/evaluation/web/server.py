"""FastAPI backend for double-blind human listening evaluation."""
from __future__ import annotations

import datetime
import json
import logging
from pathlib import Path
import random
from typing import Any, Dict, List, Literal, Optional
import uuid

from fastapi import FastAPI, HTTPException, Query as FastQuery, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

logger = logging.getLogger("musa.evaluation.web")

STATIC_DIR = Path(__file__).resolve().parent / "static"


class RatingItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    semantic_match: int = Field(ge=1, le=5, description="1-5 rating for prompt semantic match")
    musical_fit: int = Field(ge=1, le=5, description="1-5 rating for musical constraint fit")
    production_usability: int = Field(ge=1, le=5, description="1-5 rating for production usability")


class TrialSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query_id: str
    ratings: Dict[str, RatingItem] = Field(
        description="Ratings keyed by blinded candidate ID (e.g. c1, c2, c3)"
    )
    preferred_candidate: str = Field(description="Blind candidate ID of preferred choice (e.g. c1)")
    comment: Optional[str] = Field(default=None, description="Optional evaluator observation")


class SessionSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: str
    evaluator_id: str
    notes: Optional[str] = Field(default=None, description="Optional session notes")
    trials: List[TrialSubmission]


def create_app(
    trials_path: Path,
    audio_root: Path,
    output_dir: Path,
) -> FastAPI:
    """Create a configured FastAPI listening test server instance."""
    app = FastAPI(
        title="MUSA Listening Evaluation Testbed",
        description="Double-blind subjective evaluation interface comparing multimodal configurations (A, B, D)",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    trials_file = Path(trials_path).resolve()
    audio_root_dir = Path(audio_root).resolve()
    output_root = Path(output_dir).resolve()
    sessions_dir = output_root / ".sessions"
    output_root.mkdir(parents=True, exist_ok=True)
    sessions_dir.mkdir(parents=True, exist_ok=True)

    if not trials_file.is_file():
        raise FileNotFoundError(f"Trials file not found: {trials_file}")
    if not audio_root_dir.is_dir():
        raise FileNotFoundError(f"Audio root directory not found: {audio_root_dir}")

    # Load pre-computed trials
    trials_data = json.loads(trials_file.read_text())
    trials_list = trials_data.get("trials", [])
    trials_lookup = {t["query_id"]: t for t in trials_list}

    @app.get("/api/health")
    def health_check():
        return {
            "status": "ok",
            "trials_count": len(trials_list),
            "trials_file": str(trials_file),
            "audio_root": str(audio_root_dir),
            "output_dir": str(output_root),
        }

    @app.get("/api/session")
    def create_session(evaluator_id: str = FastQuery(default="anonymous")):
        """Generate a randomized, double-blind session with blinded candidates."""
        session_id = uuid.uuid4().hex
        blinded_trials = []
        unblinding_map = {}

        for trial in trials_list:
            qid = trial["query_id"]
            candidates = trial.get("candidates", {})
            if not candidates:
                continue

            # Randomize candidate display order
            config_keys = list(candidates.keys())
            random.shuffle(config_keys)

            blinded_candidates = []
            trial_unblind = {}

            for index, conf_name in enumerate(config_keys, 1):
                cid = f"c{index}"
                cand_data = candidates[conf_name]
                trial_unblind[cid] = {
                    "configuration": conf_name,
                    "sample_id": cand_data.get("sample_id"),
                    "audio_path": cand_data.get("audio_path"),
                    "labels": cand_data.get("labels", {}),
                    "score": cand_data.get("score"),
                }
                blinded_candidates.append({
                    "candidate_id": cid,
                    "label": f"Candidate {index}",
                    "audio_url": f"/audio/{cand_data.get('audio_path', '').lstrip('/')}",
                })

            unblinding_map[qid] = trial_unblind
            blinded_trials.append({
                "query_id": qid,
                "category": trial.get("category", ""),
                "description": trial.get("description", ""),
                "prompt": trial.get("prompt", ""),
                "constraints": trial.get("constraints", {}),
                "candidates": blinded_candidates,
            })

        # Save session unblinding mapping
        session_key_file = sessions_dir / f"{session_id}.unblind.json"
        session_meta = {
            "session_id": session_id,
            "evaluator_id": evaluator_id,
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "unblinding": unblinding_map,
        }
        temp_key_file = session_key_file.with_suffix(".tmp")
        temp_key_file.write_text(json.dumps(session_meta, indent=2) + "\n")
        temp_key_file.replace(session_key_file)

        return {
            "session_id": session_id,
            "evaluator_id": evaluator_id,
            "total_trials": len(blinded_trials),
            "trials": blinded_trials,
        }

    @app.post("/api/submit")
    def submit_session(submission: SessionSubmission):
        """Validate, unblind, and persist completed evaluation session."""
        session_key_file = sessions_dir / f"{submission.session_id}.unblind.json"
        if not session_key_file.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Session {submission.session_id} not found or expired.",
            )

        session_meta = json.loads(session_key_file.read_text())
        unblinding_map = session_meta["unblinding"]

        recorded_trials = []
        for trial_sub in submission.trials:
            qid = trial_sub.query_id
            if qid not in unblinding_map:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown or missing query_id in session: {qid}",
                )

            trial_unblind = unblinding_map[qid]
            raw_trial = trials_lookup.get(qid, {})

            # Unblind ratings
            unblinded_ratings = {}
            for cid, rating in trial_sub.ratings.items():
                if cid not in trial_unblind:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid candidate_id {cid} for query {qid}",
                    )
                conf = trial_unblind[cid]["configuration"]
                sample_id = trial_unblind[cid]["sample_id"]
                unblinded_ratings[conf] = {
                    "sample_id": sample_id,
                    "candidate_id": cid,
                    "semantic_match": rating.semantic_match,
                    "musical_fit": rating.musical_fit,
                    "production_usability": rating.production_usability,
                }

            # Unblind preferred candidate
            pref_cid = trial_sub.preferred_candidate
            if pref_cid not in trial_unblind:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid preferred_candidate {pref_cid} for query {qid}",
                )
            pref_conf = trial_unblind[pref_cid]["configuration"]
            pref_sample_id = trial_unblind[pref_cid]["sample_id"]

            blind_order = {cid: trial_unblind[cid]["configuration"] for cid in trial_unblind}

            recorded_trials.append({
                "query_id": qid,
                "category": raw_trial.get("category", ""),
                "description": raw_trial.get("description", ""),
                "prompt": raw_trial.get("prompt", ""),
                "constraints": raw_trial.get("constraints", {}),
                "blind_order": blind_order,
                "ratings": unblinded_ratings,
                "preferred_candidate": pref_cid,
                "preferred_configuration": pref_conf,
                "preferred_sample_id": pref_sample_id,
                "comment": trial_sub.comment,
            })

        output_record = {
            "session_id": submission.session_id,
            "evaluator_id": submission.evaluator_id,
            "submitted_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "notes": submission.notes,
            "total_trials": len(recorded_trials),
            "trials": recorded_trials,
        }

        # Write atomic record
        dest_file = output_root / f"{submission.session_id}.json"
        temp_dest = dest_file.with_suffix(".tmp")
        temp_dest.write_text(json.dumps(output_record, indent=2) + "\n")
        temp_dest.replace(dest_file)

        return {
            "status": "success",
            "session_id": submission.session_id,
            "trials_recorded": len(recorded_trials),
            "output_path": str(dest_file),
        }

    @app.get("/audio/{audio_path:path}")
    def serve_audio(audio_path: str, request: Request):
        """Stream audio loop with HTTP range support."""
        # Sanitize path to prevent path traversal
        clean_path = audio_path.strip().lstrip("/")
        resolved = (audio_root_dir / clean_path).resolve()
        if not resolved.is_relative_to(audio_root_dir):
            raise HTTPException(status_code=403, detail="Access denied: path escapes audio root")
        if not resolved.is_file() or resolved.suffix.lower() != ".wav":
            raise HTTPException(status_code=404, detail="Audio file not found")

        return FileResponse(
            str(resolved),
            media_type="audio/wav",
            headers={"Accept-Ranges": "bytes"},
        )

    # Static assets
    if STATIC_DIR.is_dir():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

        @app.get("/")
        def serve_index():
            index_path = STATIC_DIR / "index.html"
            if not index_path.is_file():
                return JSONResponse({"error": "Frontend index.html not found"}, status_code=404)
            return FileResponse(str(index_path))

    return app
