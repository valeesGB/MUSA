"""Frozen RM-007 controlled synthetic benchmark protocol, recipes, and contracts."""

from collections import Counter
import json
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from musa.generated.instrument import Record, Split
from musa.retrieval.clap import settings as clap_settings
from musa.retrieval.contracts.artifacts import file_hash

PROTOCOL = "controlled-synthetic-v1"
BENCHMARK = Path("benchmarks") / PROTOCOL
PROTOCOL_NOTE = "docs/evaluation/controlled-synthetic-protocol-v1.md"
SYNTH_LOCK = "requirements/rm007/synth.lock"
PINS = (
    SYNTH_LOCK,
    "requirements/clap.lock",
    "requirements/rm005/models.json",
    "requirements/rm005/mulan.lock",
    "requirements/rm005/clamp3.lock",
)

SAMPLE_RATE = 48000
CHANNELS = 1
WAV_SUBTYPE = "FLOAT"
DSP_VERSION = "1.0"
LOOP_BARS = 2
BEATS_PER_BAR = 4
ONE_SHOT_SECONDS = 2.5
ONE_SHOT_FRAMES = 120000

SPLITS: dict[str, list[int]] = {
    "development": [300],
    "held-out": [301, 302],
}

InstrumentId = Literal["percussion", "synth_bass", "synth_pluck"]
Form = Literal["loop", "one_shot"]
EffectId = Literal["dry", "hall_reverb", "delay", "low_pass", "overdrive"]
GrooveId = Literal["straight", "four_on_the_floor", "swung", "syncopated", "offbeat", "halftime"]
PercussionVoice = Literal["kick_drum", "snare_drum", "tom_drum", "closed_hi_hat"]

INSTRUMENT_LABELS: dict[str, str] = {
    "percussion": "Percussion",
    "synth_bass": "Synth bass",
    "synth_pluck": "Synth pluck",
}

GROOVE_LABELS: dict[str, str] = {
    "straight": "straight",
    "four_on_the_floor": "four-on-the-floor",
    "swung": "swung",
    "syncopated": "syncopated",
    "offbeat": "offbeat",
    "halftime": "halftime",
}

PERCUSSION_VOICE_LABELS: dict[str, str] = {
    "kick_drum": "kick drum",
    "snare_drum": "snare drum",
    "tom_drum": "tom drum",
    "closed_hi_hat": "closed hi-hat",
}

PITCH_REGISTER_LABELS: dict[str, str] = {
    "low": "Low-pitched",
    "mid_low": "Mid-low-pitched",
    "mid": "Mid-pitched",
    "high": "High-pitched",
}

EFFECT_PHRASES: dict[str, str] = {
    "dry": "dry with no added effects",
    "hall_reverb": "with long hall reverb",
    "delay": "with rhythmic delay echo repeats",
    "low_pass": "with a heavy low-pass filter",
    "overdrive": "with gritty overdrive distortion",
}

EFFECT_PARAMS: dict[str, dict[str, object]] = {
    "dry": {
        "kind": "identity",
        "target_peak_dbfs": -1.0,
    },
    "hall_reverb": {
        "kind": "synthetic_hall_ir",
        "rt60_s": 2.8,
        "pre_delay_ms": 25.0,
        "damping_hz": 4500.0,
        "dry_mix": 0.65,
        "wet_mix": 0.55,
        "ir_seed_offset": 1001,
        "loop_wrap": True,
        "one_shot_fade_out_ms": 20.0,
        "rms_match_dry": True,
        "peak_ceiling_dbfs": -1.0,
    },
    "delay": {
        "kind": "feedback_delay",
        "loop_subdivision_beats": 0.75,
        "one_shot_delay_ms": 250.0,
        "feedback": 0.48,
        "dry_mix": 0.85,
        "wet_mix": 0.50,
        "feedback_lpf_hz": 4000.0,
        "loop_wrap": True,
        "one_shot_fade_out_ms": 20.0,
        "rms_match_dry": True,
        "peak_ceiling_dbfs": -1.0,
    },
    "low_pass": {
        "kind": "butterworth_sos",
        "order": 4,
        "cutoff_hz_by_instrument": {
            "percussion": 800.0,
            "synth_bass": 300.0,
            "synth_pluck": 800.0,
        },
        "rms_match_dry": True,
        "peak_ceiling_dbfs": -1.0,
    },
    "overdrive": {
        "kind": "tanh_soft_clip",
        "drive_gain": 6.0,
        "tone_lpf_hz": 6500.0,
        "dc_block_hz": 20.0,
        "rms_match_dry": True,
        "peak_ceiling_dbfs": -1.0,
    },
}

EXPECTED_PROFILE_COUNTS: dict[tuple[str, str], int] = {
    ("percussion", "loop"): 5,
    ("percussion", "one_shot"): 4,
    ("synth_bass", "loop"): 4,
    ("synth_bass", "one_shot"): 4,
    ("synth_pluck", "loop"): 4,
    ("synth_pluck", "one_shot"): 4,
}


def loop_frames(tempo_bpm: int) -> int:
    """Return the exact integer frame count for a two-bar 4/4 loop at 48 kHz."""
    numerator = SAMPLE_RATE * LOOP_BARS * BEATS_PER_BAR * 60
    if tempo_bpm <= 0 or numerator % tempo_bpm != 0:
        raise ValueError(f"tempo {tempo_bpm} does not yield an exact integer frame count at {SAMPLE_RATE} Hz")
    return numerator // tempo_bpm


class DryProfile(Record):
    profile_id: str
    instrument_id: InstrumentId
    form: Form
    tempo_bpm: int | None = None
    key: str | None = None
    pitch: str | None = None
    pitch_hz: float | None = None
    groove: GrooveId | None = None
    percussion_voice: PercussionVoice | None = None
    expected_frames: int = Field(gt=0)
    synthesis: dict[str, float | int | str | bool | None]

    @model_validator(mode="after")
    def check_profile_domain(self):
        if self.form == "loop":
            if self.tempo_bpm is None or self.groove is None:
                raise ValueError("loop profiles require tempo_bpm and groove")
            if self.expected_frames != loop_frames(self.tempo_bpm):
                raise ValueError("loop expected_frames disagrees with two-bar 48 kHz duration")
            if self.pitch is not None or self.pitch_hz is not None or self.percussion_voice is not None:
                raise ValueError("loop profiles must not set one-shot pitch or percussion_voice")
            if self.instrument_id == "percussion" and self.key is not None:
                raise ValueError("percussion loops must have key=None")
            if self.instrument_id != "percussion" and self.key is None:
                raise ValueError("melodic loops require key")
        else:
            if self.tempo_bpm is not None or self.groove is not None or self.key is not None:
                raise ValueError("one-shot profiles must not set tempo_bpm, groove, or key")
            if self.expected_frames != ONE_SHOT_FRAMES:
                raise ValueError("one-shot expected_frames must equal 120000 (2.5 s at 48 kHz)")
            if self.pitch is None:
                raise ValueError("one-shot profiles require pitch")
            if self.instrument_id == "percussion" and self.percussion_voice is None:
                raise ValueError("percussion one-shots require percussion_voice")
            if self.instrument_id != "percussion":
                if self.percussion_voice is not None:
                    raise ValueError("melodic one-shots must not set percussion_voice")
                if self.pitch_hz is None or self.pitch_hz <= 0:
                    raise ValueError("melodic one-shots require positive pitch_hz")
        return self


class RecipeAttributes(Record):
    instrument_id: InstrumentId
    form: Form
    tempo_bpm: int | None
    key: str | None
    pitch: str | None
    groove: GrooveId | None
    percussion_voice: PercussionVoice | None
    effect_id: EffectId


class RecipeCondition(Record):
    condition_id: str
    profile_id: str
    effect_id: EffectId
    prompt: str
    attributes: RecipeAttributes
    expected_frames: int = Field(gt=0)


class SynthRequest(Record):
    attempt_id: str
    condition_id: str
    profile_id: str
    instrument_id: InstrumentId
    form: Form
    effect_id: EffectId
    seed: int
    split: Split
    prompt: str
    expected_frames: int = Field(gt=0)
    attributes: RecipeAttributes


class SynthQuery(Record):
    query_id: str
    condition_id: str
    profile_id: str
    effect_id: EffectId
    text: str
    required_attributes: RecipeAttributes


def default_profiles() -> list[DryProfile]:
    """Return the 25 frozen RM-007 dry profiles."""
    perc_loop_base = {
        "engine": "drum_kit_v1",
        "kick_base_hz": 54.0,
        "snare_body_hz": 195.0,
        "hat_hp_hz": 7200.0,
        "microtiming_jitter_ms": 4.0,
        "velocity_jitter": 0.08,
    }
    bass_loop_base = {
        "engine": "subtractive_bass_v1",
        "oscillator": "polyblep_saw_sub",
        "sub_mix": 0.45,
        "filter_cutoff_hz": 680.0,
        "filter_env_hz": 900.0,
        "filter_q": 1.4,
        "attack_ms": 6.0,
        "decay_ms": 180.0,
        "sustain": 0.55,
        "release_ms": 45.0,
        "detune_cents_jitter": 5.0,
        "cutoff_jitter_ratio": 0.12,
    }
    bass_shot_base = {
        "engine": "subtractive_bass_v1",
        "oscillator": "polyblep_saw_sub",
        "sub_mix": 0.45,
        "filter_cutoff_hz": 620.0,
        "filter_env_hz": 1100.0,
        "filter_q": 1.6,
        "attack_ms": 5.0,
        "decay_ms": 340.0,
        "sustain": 0.35,
        "release_ms": 220.0,
        "note_duration_s": 1.0,
        "detune_cents_jitter": 6.0,
        "cutoff_jitter_ratio": 0.12,
    }
    pluck_loop_base = {
        "engine": "subtractive_pluck_v1",
        "oscillator": "polyblep_saw_triangle",
        "triangle_mix": 0.35,
        "filter_cutoff_hz": 950.0,
        "filter_env_hz": 3200.0,
        "filter_q": 1.2,
        "attack_ms": 2.0,
        "decay_ms": 140.0,
        "sustain": 0.0,
        "release_ms": 60.0,
        "detune_cents_jitter": 5.0,
        "cutoff_jitter_ratio": 0.12,
    }
    pluck_shot_base = {
        "engine": "subtractive_pluck_v1",
        "oscillator": "polyblep_saw_triangle",
        "triangle_mix": 0.35,
        "filter_cutoff_hz": 900.0,
        "filter_env_hz": 3600.0,
        "filter_q": 1.3,
        "attack_ms": 2.0,
        "decay_ms": 260.0,
        "sustain": 0.0,
        "release_ms": 180.0,
        "note_duration_s": 0.45,
        "detune_cents_jitter": 6.0,
        "cutoff_jitter_ratio": 0.12,
    }

    rows = [
        # Percussion loops (5)
        DryProfile(
            profile_id="perc-loop-01", instrument_id="percussion", form="loop",
            tempo_bpm=96, groove="straight", expected_frames=loop_frames(96),
            synthesis={**perc_loop_base, "pattern": "boom_bap_straight", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="perc-loop-02", instrument_id="percussion", form="loop",
            tempo_bpm=120, groove="four_on_the_floor", expected_frames=loop_frames(120),
            synthesis={**perc_loop_base, "pattern": "house_four_on_floor", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="perc-loop-03", instrument_id="percussion", form="loop",
            tempo_bpm=120, groove="swung", expected_frames=loop_frames(120),
            synthesis={**perc_loop_base, "pattern": "swung_sixteenth", "swing_ratio": 0.62},
        ),
        DryProfile(
            profile_id="perc-loop-04", instrument_id="percussion", form="loop",
            tempo_bpm=128, groove="syncopated", expected_frames=loop_frames(128),
            synthesis={**perc_loop_base, "pattern": "broken_syncopated", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="perc-loop-05", instrument_id="percussion", form="loop",
            tempo_bpm=144, groove="halftime", expected_frames=loop_frames(144),
            synthesis={**perc_loop_base, "pattern": "halftime_double_hats", "swing_ratio": 0.5},
        ),
        # Percussion one-shots (4)
        DryProfile(
            profile_id="perc-shot-01", instrument_id="percussion", form="one_shot",
            pitch="low", pitch_hz=55.0, percussion_voice="kick_drum", expected_frames=ONE_SHOT_FRAMES,
            synthesis={"engine": "drum_oneshot_v1", "voice": "kick_drum", "start_hz": 165.0, "end_hz": 55.0,
                       "pitch_decay_ms": 48.0, "amp_decay_ms": 320.0, "click_level": 0.25, "pitch_jitter_ratio": 0.03},
        ),
        DryProfile(
            profile_id="perc-shot-02", instrument_id="percussion", form="one_shot",
            pitch="mid", pitch_hz=200.0, percussion_voice="snare_drum", expected_frames=ONE_SHOT_FRAMES,
            synthesis={"engine": "drum_oneshot_v1", "voice": "snare_drum", "body_hz": 200.0, "body_decay_ms": 140.0,
                       "noise_bp_low_hz": 1200.0, "noise_bp_high_hz": 6800.0, "noise_decay_ms": 220.0, "noise_mix": 0.72},
        ),
        DryProfile(
            profile_id="perc-shot-03", instrument_id="percussion", form="one_shot",
            pitch="mid_low", pitch_hz=110.0, percussion_voice="tom_drum", expected_frames=ONE_SHOT_FRAMES,
            synthesis={"engine": "drum_oneshot_v1", "voice": "tom_drum", "start_hz": 190.0, "end_hz": 110.0,
                       "pitch_decay_ms": 75.0, "amp_decay_ms": 420.0, "click_level": 0.15, "pitch_jitter_ratio": 0.03},
        ),
        DryProfile(
            profile_id="perc-shot-04", instrument_id="percussion", form="one_shot",
            pitch="high", pitch_hz=None, percussion_voice="closed_hi_hat", expected_frames=ONE_SHOT_FRAMES,
            synthesis={"engine": "drum_oneshot_v1", "voice": "closed_hi_hat", "hp_hz": 6800.0,
                       "band_center_hz": 9500.0, "amp_decay_ms": 95.0, "metallic_mix": 0.45},
        ),
        # Synth bass loops (4)
        DryProfile(
            profile_id="bass-loop-01", instrument_id="synth_bass", form="loop",
            tempo_bpm=96, key="C minor", groove="straight", expected_frames=loop_frames(96),
            synthesis={**bass_loop_base, "root_midi": 36, "mode": "minor", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="bass-loop-02", instrument_id="synth_bass", form="loop",
            tempo_bpm=120, key="A minor", groove="syncopated", expected_frames=loop_frames(120),
            synthesis={**bass_loop_base, "root_midi": 33, "mode": "minor", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="bass-loop-03", instrument_id="synth_bass", form="loop",
            tempo_bpm=128, key="F minor", groove="offbeat", expected_frames=loop_frames(128),
            synthesis={**bass_loop_base, "root_midi": 41, "mode": "minor", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="bass-loop-04", instrument_id="synth_bass", form="loop",
            tempo_bpm=144, key="D minor", groove="halftime", expected_frames=loop_frames(144),
            synthesis={**bass_loop_base, "root_midi": 38, "mode": "minor", "swing_ratio": 0.5},
        ),
        # Synth bass one-shots (4)
        DryProfile(
            profile_id="bass-shot-01", instrument_id="synth_bass", form="one_shot",
            pitch="C2", pitch_hz=65.41, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**bass_shot_base, "midi_note": 36},
        ),
        DryProfile(
            profile_id="bass-shot-02", instrument_id="synth_bass", form="one_shot",
            pitch="E2", pitch_hz=82.41, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**bass_shot_base, "midi_note": 40},
        ),
        DryProfile(
            profile_id="bass-shot-03", instrument_id="synth_bass", form="one_shot",
            pitch="G2", pitch_hz=98.0, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**bass_shot_base, "midi_note": 43},
        ),
        DryProfile(
            profile_id="bass-shot-04", instrument_id="synth_bass", form="one_shot",
            pitch="A2", pitch_hz=110.0, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**bass_shot_base, "midi_note": 45},
        ),
        # Synth pluck loops (4)
        DryProfile(
            profile_id="pluck-loop-01", instrument_id="synth_pluck", form="loop",
            tempo_bpm=96, key="G major", groove="straight", expected_frames=loop_frames(96),
            synthesis={**pluck_loop_base, "root_midi": 55, "mode": "major", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="pluck-loop-02", instrument_id="synth_pluck", form="loop",
            tempo_bpm=120, key="C major", groove="syncopated", expected_frames=loop_frames(120),
            synthesis={**pluck_loop_base, "root_midi": 60, "mode": "major", "swing_ratio": 0.5},
        ),
        DryProfile(
            profile_id="pluck-loop-03", instrument_id="synth_pluck", form="loop",
            tempo_bpm=128, key="A minor", groove="swung", expected_frames=loop_frames(128),
            synthesis={**pluck_loop_base, "root_midi": 57, "mode": "minor", "swing_ratio": 0.62},
        ),
        DryProfile(
            profile_id="pluck-loop-04", instrument_id="synth_pluck", form="loop",
            tempo_bpm=144, key="E minor", groove="halftime", expected_frames=loop_frames(144),
            synthesis={**pluck_loop_base, "root_midi": 64, "mode": "minor", "swing_ratio": 0.5},
        ),
        # Synth pluck one-shots (4)
        DryProfile(
            profile_id="pluck-shot-01", instrument_id="synth_pluck", form="one_shot",
            pitch="C4", pitch_hz=261.63, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**pluck_shot_base, "midi_note": 60},
        ),
        DryProfile(
            profile_id="pluck-shot-02", instrument_id="synth_pluck", form="one_shot",
            pitch="E4", pitch_hz=329.63, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**pluck_shot_base, "midi_note": 64},
        ),
        DryProfile(
            profile_id="pluck-shot-03", instrument_id="synth_pluck", form="one_shot",
            pitch="G4", pitch_hz=392.0, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**pluck_shot_base, "midi_note": 67},
        ),
        DryProfile(
            profile_id="pluck-shot-04", instrument_id="synth_pluck", form="one_shot",
            pitch="A4", pitch_hz=440.0, expected_frames=ONE_SHOT_FRAMES,
            synthesis={**pluck_shot_base, "midi_note": 69},
        ),
    ]
    return rows


def canonical_prompt(profile: DryProfile, effect_id: EffectId) -> str:
    """Return the single canonical English production prompt for a condition."""
    effect_phrase = EFFECT_PHRASES[effect_id]
    if profile.instrument_id == "percussion" and profile.form == "loop":
        return (
            f"Percussion loop at {profile.tempo_bpm} BPM "
            f"with a {GROOVE_LABELS[profile.groove]} groove, {effect_phrase}."
        )
    if profile.instrument_id == "percussion" and profile.form == "one_shot":
        return (
            f"{PITCH_REGISTER_LABELS[profile.pitch]} "
            f"{PERCUSSION_VOICE_LABELS[profile.percussion_voice]} percussion one-shot, {effect_phrase}."
        )
    instrument_label = INSTRUMENT_LABELS[profile.instrument_id]
    if profile.form == "loop":
        return (
            f"{instrument_label} loop in {profile.key} at {profile.tempo_bpm} BPM "
            f"with a {GROOVE_LABELS[profile.groove]} groove, {effect_phrase}."
        )
    return f"{instrument_label} one-shot on note {profile.pitch}, {effect_phrase}."


def planned_recipes(profiles: list[DryProfile]) -> list[RecipeCondition]:
    """Cross the 25 frozen dry profiles with all 5 production effects (125 conditions)."""
    recipes = []
    for profile in profiles:
        for effect_id in EFFECT_PHRASES:
            attributes = RecipeAttributes(
                instrument_id=profile.instrument_id,
                form=profile.form,
                tempo_bpm=profile.tempo_bpm,
                key=profile.key,
                pitch=profile.pitch,
                groove=profile.groove,
                percussion_voice=profile.percussion_voice,
                effect_id=effect_id,
            )
            recipes.append(
                RecipeCondition(
                    condition_id=f"{profile.profile_id}:{effect_id}",
                    profile_id=profile.profile_id,
                    effect_id=effect_id,
                    prompt=canonical_prompt(profile, effect_id),
                    attributes=attributes,
                    expected_frames=profile.expected_frames,
                )
            )
    return recipes


def planned_attempts(recipes: list[RecipeCondition]) -> list[SynthRequest]:
    """Schedule all 375 deterministic render attempts (125 development first, 250 held-out next)."""
    return [
        SynthRequest(
            attempt_id=f"{recipe.condition_id}:{seed}",
            condition_id=recipe.condition_id,
            profile_id=recipe.profile_id,
            instrument_id=recipe.attributes.instrument_id,
            form=recipe.attributes.form,
            effect_id=recipe.effect_id,
            seed=seed,
            split=split,
            prompt=recipe.prompt,
            expected_frames=recipe.expected_frames,
            attributes=recipe.attributes,
        )
        for split, seeds in SPLITS.items()
        for seed in seeds
        for recipe in recipes
    ]


def planned_queries(recipes: list[RecipeCondition]) -> list[SynthQuery]:
    """Create one canonical query per condition using the exact render prompt."""
    return [
        SynthQuery(
            query_id=recipe.condition_id,
            condition_id=recipe.condition_id,
            profile_id=recipe.profile_id,
            effect_id=recipe.effect_id,
            text=recipe.prompt,
            required_attributes=recipe.attributes,
        )
        for recipe in recipes
    ]


def prompt_to_recipe_map(recipes: list[RecipeCondition]) -> dict[str, RecipeCondition]:
    """Build a bijective map from exact canonical prompt text to its frozen render recipe."""
    mapping: dict[str, RecipeCondition] = {}
    folded: set[str] = set()
    for recipe in recipes:
        key = recipe.prompt.strip()
        lowered = key.casefold()
        if not key or lowered in folded:
            raise ValueError(f"duplicate or empty canonical prompt: {recipe.prompt!r}")
        folded.add(lowered)
        mapping[key] = recipe
    return mapping


def matches_query(query: SynthQuery, candidate: SynthRequest | RecipeCondition) -> bool:
    """Return True iff candidate satisfies every requested attribute of query."""
    return candidate.attributes == query.required_attributes


def parse_lockfile(path: Path) -> dict[str, str]:
    packages: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, version = line.partition("==")
        if not sep or not name or not version:
            raise ValueError(f"invalid pin entry in {path}: {raw!r}")
        packages[name] = version
    return packages


def inherited_model_settings(repo: Path) -> dict[str, object]:
    """Return the pinned RM-005/RM-006 retrieval model manifests."""
    clap = clap_settings()
    alternative = json.loads((repo / "requirements/rm005/models.json").read_bytes())
    return {
        "clap": clap,
        "mulan": alternative["mulan"],
        "clamp3": alternative["clamp3"],
    }


def build_settings(repo: Path) -> dict[str, object]:
    """Build the complete frozen RM-007 settings dictionary."""
    synth_packages = parse_lockfile(repo / SYNTH_LOCK)
    return {
        "version": 1,
        "protocol": PROTOCOL,
        "renderer": {
            "backend": "numpy_scipy_cpu",
            "dsp_version": DSP_VERSION,
            "sample_rate": SAMPLE_RATE,
            "channels": CHANNELS,
            "wav_subtype": WAV_SUBTYPE,
            "internal_dtype": "float64",
            "output_dtype": "float32",
            "loop_bars": LOOP_BARS,
            "time_signature": "4/4",
            "one_shot_seconds": ONE_SHOT_SECONDS,
            "one_shot_frames": ONE_SHOT_FRAMES,
            "prng": "PCG64",
            "dry_first_derivation": True,
            "fixed_frames_across_effects": True,
            "normalization": "peak_-1dbfs_dry_rms_matched_effects",
            "packages": synth_packages,
        },
        "splits": SPLITS,
        "effect_phrases": EFFECT_PHRASES,
        "effect_params": EFFECT_PARAMS,
        "models": inherited_model_settings(repo),
        "scoring": {
            "relevance_rule": "exact_all_requested_attributes",
            "tie_break": ["score_desc", "candidate_id_asc"],
            "random_seed": 42,
            "random_hash_template": "{seed}:{query_id}:{candidate_id}",
            "metadata_match_score": 1,
            "metadata_nonmatch_score": 0,
            "lead_metrics": [
                "hit_at_1", "hit_at_5", "hit_at_10",
                "recall_at_1", "recall_at_5", "recall_at_10",
            ],
            "additional_metrics": [
                "precision_at_k",
                "correct_count_at_k",
                "full_ap",
                "effect_only_ap",
                "same_seed_win_tie_loss",
                "paired_model_differences",
            ],
            "plot_cutoffs": [1, 5, 10],
            "expected_held_out_catalog_size": 250,
            "expected_held_out_matches_per_query": 2,
            "expected_effect_only_pool_size": 10,
            "scope_disclaimer": "Measures recipe-defined relevance. Perceived realism remains unmeasured.",
        },
        "limits": {
            "attempts": 375,
            "development_attempts": 125,
            "held_out_attempts": 250,
            "storage_gib": 2,
            "render_wall_seconds": 600,
            "retrieval_wall_seconds_per_model": 3600,
        },
    }


def load_protocol(
    repo: Path,
) -> tuple[str, dict[str, object], list[DryProfile], list[RecipeCondition], list[SynthRequest], list[SynthQuery]]:
    """Verify SHA256SUMS and all structural invariants of the frozen RM-007 protocol."""
    root = repo / BENCHMARK
    receipt = root / "SHA256SUMS"
    json_names = ("settings", "profiles", "recipes", "attempts", "queries")
    expected_files = {str(BENCHMARK / f"{name}.json") for name in json_names}
    expected_files.update((PROTOCOL_NOTE, *PINS))

    entries = [line.split("  ", 1) for line in receipt.read_text().splitlines() if line.strip()]
    if len(entries) != len(expected_files) or {relative for _, relative in entries} != expected_files:
        raise ValueError("incomplete or duplicate RM-007 checksum entries")
    for digest, relative in entries:
        if file_hash(repo / relative) != digest:
            raise ValueError(f"frozen RM-007 input changed: {relative}")

    settings, raw_profiles, raw_recipes, raw_attempts, raw_queries = [
        json.loads((root / f"{name}.json").read_bytes()) for name in json_names
    ]

    expected_settings = build_settings(repo)
    if settings != expected_settings:
        raise ValueError("frozen RM-007 settings disagree with pinned protocol definition")

    profiles = [DryProfile.model_validate(row) for row in raw_profiles]
    if profiles != default_profiles() or len(profiles) != 25 or len({p.profile_id for p in profiles}) != 25:
        raise ValueError("invalid RM-007 dry profile grid")
    profile_counts = Counter((p.instrument_id, p.form) for p in profiles)
    if dict(profile_counts) != EXPECTED_PROFILE_COUNTS:
        raise ValueError("invalid RM-007 dry profile counts by instrument and form")

    recipes = [RecipeCondition.model_validate(row) for row in raw_recipes]
    if recipes != planned_recipes(profiles) or len(recipes) != 125:
        raise ValueError("invalid RM-007 recipe conditions")
    if len({r.condition_id for r in recipes}) != 125 or len({r.attributes for r in recipes}) != 125:
        raise ValueError("duplicate RM-007 condition identity or attribute tuple")
    prompt_map = prompt_to_recipe_map(recipes)
    if len(prompt_map) != 125:
        raise ValueError("RM-007 canonical prompts are not bijective with recipes")

    attempts = [SynthRequest.model_validate(row) for row in raw_attempts]
    if attempts != planned_attempts(recipes) or len(attempts) != 375 or len({a.attempt_id for a in attempts}) != 375:
        raise ValueError("invalid RM-007 attempt schedule or execution order")
    if any(a.split != "development" for a in attempts[:125]) or any(a.split != "held-out" for a in attempts[125:]):
        raise ValueError("development attempts must precede held-out attempts")

    # Frame counts must be fixed across all five effect variants of each (profile_id, seed) stem.
    stem_frames: dict[tuple[str, int], set[int]] = {}
    for attempt in attempts:
        stem_frames.setdefault((attempt.profile_id, attempt.seed), set()).add(attempt.expected_frames)
    if len(stem_frames) != 75 or any(len(frames) != 1 for frames in stem_frames.values()):
        raise ValueError("frame counts vary across effect variants of a dry stem")

    queries = [SynthQuery.model_validate(row) for row in raw_queries]
    if queries != planned_queries(recipes) or len(queries) != 125 or len({q.query_id for q in queries}) != 125:
        raise ValueError("invalid RM-007 canonical query bank")

    held_out = [a for a in attempts if a.split == "held-out"]
    if len(held_out) != 250:
        raise ValueError("RM-007 held-out catalog must contain 250 attempts")
    for query in queries:
        if query.text not in prompt_map or prompt_map[query.text].condition_id != query.condition_id:
            raise ValueError(f"query text does not map cleanly to its render recipe: {query.query_id}")
        positives = [a for a in held_out if matches_query(query, a)]
        if len(positives) != 2:
            raise ValueError(f"query {query.query_id} has {len(positives)} held-out matches instead of 2")
        profile_pool = [a for a in held_out if a.profile_id == query.profile_id]
        if len(profile_pool) != 10:
            raise ValueError(f"query {query.query_id} has {len(profile_pool)} effect-only candidates instead of 10")

    return file_hash(receipt), settings, profiles, recipes, attempts, queries
