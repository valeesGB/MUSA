"""Deterministic CPU NumPy/SciPy synthesis and effect DSP for RM-007."""

import hashlib
import math
import struct

import numpy as np
from scipy import signal

from musa.generated.controlled_synthetic import (
    CHANNELS,
    EFFECT_PHRASES,
    SAMPLE_RATE,
    DryProfile,
)

MINOR_SCALE = (0, 2, 3, 5, 7, 8, 10, 12)
MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11, 12)


def _seed_uint128(tag: str) -> int:
    return int.from_bytes(hashlib.sha256(tag.encode("utf-8")).digest()[:16], "big")


def stem_rng(profile_id: str, seed: int) -> np.random.Generator:
    """Isolated deterministic PRNG for a single (profile_id, seed) dry stem."""
    return np.random.Generator(np.random.PCG64(_seed_uint128(f"rm007:dry:{profile_id}:{seed}")))


def effect_rng(profile_id: str, seed: int, effect_id: str, offset: int = 0) -> np.random.Generator:
    """Isolated deterministic PRNG for effect DSP (never perturbs dry synthesis)."""
    return np.random.Generator(np.random.PCG64(_seed_uint128(f"rm007:fx:{profile_id}:{seed}:{effect_id}:{offset}")))


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def db_to_linear(db: float) -> float:
    return 10.0 ** (db / 20.0)


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x * x) + 1e-18))


def normalize_peak(x: np.ndarray, target_dbfs: float = -1.0) -> np.ndarray:
    peak = float(np.max(np.abs(x)))
    if peak <= 1e-12:
        raise ValueError("rendered audio is silent")
    return x * (db_to_linear(target_dbfs) / peak)


def match_rms_and_ceiling(
    wet: np.ndarray, dry: np.ndarray, peak_ceiling_dbfs: float = -1.0
) -> np.ndarray:
    target = rms(dry)
    current = rms(wet)
    out = wet * (target / current) if current > 1e-12 else wet.copy()
    ceiling = db_to_linear(peak_ceiling_dbfs)
    peak = float(np.max(np.abs(out)))
    if peak > ceiling:
        out = out * (ceiling / peak)
    return out


def _polyblep(phase: np.ndarray, dt: float) -> np.ndarray:
    out = np.zeros_like(phase)
    m1 = phase < dt
    t1 = phase[m1] / dt
    out[m1] = t1 + t1 - t1 * t1 - 1.0
    m2 = phase > 1.0 - dt
    t2 = (phase[m2] - 1.0) / dt
    out[m2] = t2 * t2 + t2 + t2 + 1.0
    return out


def _polyblep_saw(freq_hz: float, n: int, phase0: float = 0.0) -> np.ndarray:
    dt = freq_hz / SAMPLE_RATE
    phase = (phase0 + np.arange(n, dtype=np.float64) * dt) % 1.0
    return (2.0 * phase - 1.0) - _polyblep(phase, dt)


def _triangle(freq_hz: float, n: int, phase0: float = 0.0) -> np.ndarray:
    dt = freq_hz / SAMPLE_RATE
    phase = (phase0 + np.arange(n, dtype=np.float64) * dt) % 1.0
    return 4.0 * np.abs(phase - 0.5) - 1.0


def _adsr(
    n_total: int,
    gate_samples: int,
    attack_ms: float,
    decay_ms: float,
    sustain: float,
    release_ms: float,
) -> np.ndarray:
    a = max(1, int(round(SAMPLE_RATE * attack_ms / 1000.0)))
    d = max(1, int(round(SAMPLE_RATE * decay_ms / 1000.0)))
    r = max(1, int(round(SAMPLE_RATE * release_ms / 1000.0)))
    env = np.zeros(n_total, dtype=np.float64)
    g = min(gate_samples, n_total)
    # Attack
    a_end = min(a, g)
    if a_end > 0:
        env[:a_end] = np.linspace(0.0, 1.0, a_end, endpoint=False)
    # Decay
    d_end = min(a_end + d, g)
    if d_end > a_end:
        t = np.linspace(0.0, 1.0, d_end - a_end, endpoint=False)
        env[a_end:d_end] = sustain + (1.0 - sustain) * np.exp(-5.0 * t)
    # Sustain
    if g > d_end:
        env[d_end:g] = sustain
    # Release
    rel_start_val = env[g - 1] if g > 0 else 0.0
    r_end = min(g + r, n_total)
    if r_end > g and rel_start_val > 0.0:
        t = np.linspace(0.0, 1.0, r_end - g, endpoint=True)
        env[g:r_end] = rel_start_val * np.exp(-6.0 * t)
    return env


def _add_at(buf: np.ndarray, start: int, hit: np.ndarray, *, wrap: bool) -> None:
    n = len(buf)
    m = len(hit)
    if start < 0:
        start = start % n if wrap else 0
    if not wrap:
        end = min(start + m, n)
        if end > start:
            buf[start:end] += hit[: end - start]
        return
    idx = (start + np.arange(m)) % n
    np.add.at(buf, idx, hit)


def _synth_kick(
    rng: np.random.Generator,
    start_hz: float = 165.0,
    end_hz: float = 55.0,
    pitch_decay_ms: float = 48.0,
    amp_decay_ms: float = 320.0,
    click_level: float = 0.25,
    length_s: float = 0.65,
) -> np.ndarray:
    n = int(round(SAMPLE_RATE * length_s))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    f_t = end_hz + (start_hz - end_hz) * np.exp(-t / (pitch_decay_ms / 1000.0))
    phase = 2.0 * math.pi * np.cumsum(f_t) / SAMPLE_RATE
    body = np.sin(phase) * np.exp(-t / (amp_decay_ms / 1000.0))
    # Subtle soft transient click
    click_n = min(n, int(round(SAMPLE_RATE * 0.008)))
    click = np.zeros(n, dtype=np.float64)
    click_noise = rng.standard_normal(click_n)
    sos = signal.butter(2, [900.0, 5000.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    click[:click_n] = signal.sosfilt(sos, click_noise) * np.exp(-np.arange(click_n) / (SAMPLE_RATE * 0.002))
    out = body + click_level * click
    fade = min(64, n)
    out[:fade] *= np.linspace(0.0, 1.0, fade)
    out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out


def _synth_snare(
    rng: np.random.Generator,
    body_hz: float = 200.0,
    body_decay_ms: float = 140.0,
    noise_bp_low_hz: float = 1200.0,
    noise_bp_high_hz: float = 6800.0,
    noise_decay_ms: float = 220.0,
    noise_mix: float = 0.72,
    length_s: float = 0.55,
) -> np.ndarray:
    n = int(round(SAMPLE_RATE * length_s))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    f_t = body_hz * (1.0 + 0.35 * np.exp(-t / 0.015))
    body = np.sin(2.0 * math.pi * np.cumsum(f_t) / SAMPLE_RATE) * np.exp(-t / (body_decay_ms / 1000.0))
    raw_noise = rng.standard_normal(n)
    sos = signal.butter(3, [noise_bp_low_hz, noise_bp_high_hz], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    wires = signal.sosfilt(sos, raw_noise) * np.exp(-t / (noise_decay_ms / 1000.0))
    wires = wires / (np.max(np.abs(wires)) + 1e-12)
    out = (1.0 - noise_mix) * body + noise_mix * wires
    fade = min(48, n)
    out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out


def _synth_hi_hat(
    rng: np.random.Generator,
    hp_hz: float = 6800.0,
    band_center_hz: float = 9500.0,
    amp_decay_ms: float = 95.0,
    metallic_mix: float = 0.45,
    length_s: float = 0.35,
) -> np.ndarray:
    n = int(round(SAMPLE_RATE * length_s))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    # 808-inspired inharmonic metallic square cluster
    ratios = (1.0, 1.342, 1.617, 1.926, 2.502, 2.663)
    base = 310.0 * (1.0 + rng.uniform(-0.02, 0.02))
    metal = np.zeros(n, dtype=np.float64)
    for r in ratios:
        metal += np.sign(np.sin(2.0 * math.pi * base * r * t + rng.uniform(0.0, 2.0 * math.pi)))
    metal /= len(ratios)
    noise = rng.standard_normal(n)
    raw = metallic_mix * metal + (1.0 - metallic_mix) * noise
    sos_hp = signal.butter(4, hp_hz, btype="highpass", fs=SAMPLE_RATE, output="sos")
    sos_bp = signal.butter(
        2, [max(hp_hz, band_center_hz * 0.7), min(20000.0, band_center_hz * 1.4)],
        btype="bandpass", fs=SAMPLE_RATE, output="sos",
    )
    filtered = 0.65 * signal.sosfilt(sos_hp, raw) + 0.35 * signal.sosfilt(sos_bp, raw)
    env = np.exp(-t / (amp_decay_ms / 1000.0))
    out = filtered * env
    fade = min(32, n)
    out[:fade] *= np.linspace(0.0, 1.0, fade)
    out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out / (np.max(np.abs(out)) + 1e-12)


def _step_sample_positions(n_frames: int, steps: int, swing_ratio: float) -> list[int]:
    """Return sample offsets for 32 16th-note steps across a 2-bar loop."""
    step_f = n_frames / steps
    positions = []
    for i in range(steps):
        pair = i // 2
        if i % 2 == 0:
            pos = pair * 2.0 * step_f
        else:
            pos = (pair * 2.0 + 2.0 * swing_ratio) * step_f
        positions.append(int(round(pos)) % n_frames)
    return positions


def _render_percussion_loop(profile: DryProfile, rng: np.random.Generator) -> np.ndarray:
    syn = profile.synthesis
    n = profile.expected_frames
    buf = np.zeros(n, dtype=np.float64)
    swing = float(syn["swing_ratio"])
    positions = _step_sample_positions(n, 32, swing)
    jitter_samples = int(round(SAMPLE_RATE * float(syn["microtiming_jitter_ms"]) / 1000.0))
    vel_jitter = float(syn["velocity_jitter"])

    kick_hz = float(syn["kick_base_hz"]) * rng.uniform(0.96, 1.04)
    snare_hz = float(syn["snare_body_hz"]) * rng.uniform(0.96, 1.04)
    hat_hp = float(syn["hat_hp_hz"]) * rng.uniform(0.95, 1.05)

    pattern = str(syn["pattern"])
    if pattern == "boom_bap_straight":
        kicks = [0, 7, 10, 16, 22, 26]
        snares = [4, 12, 20, 28]
        hats = list(range(0, 32, 2))
        open_hats = [14, 30]
    elif pattern == "house_four_on_floor":
        kicks = [0, 4, 8, 12, 16, 20, 24, 28]
        snares = [4, 12, 20, 28]
        hats = list(range(0, 32, 2))
        open_hats = [2, 6, 10, 14, 18, 22, 26, 30]
    elif pattern == "swung_sixteenth":
        kicks = [0, 6, 10, 16, 22, 27]
        snares = [4, 12, 20, 28]
        hats = list(range(0, 32, 1))
        open_hats = [14, 30]
    elif pattern == "broken_syncopated":
        kicks = [0, 3, 10, 14, 19, 24, 29]
        snares = [6, 12, 22, 28]
        hats = [0, 2, 3, 5, 8, 10, 11, 14, 16, 18, 19, 21, 24, 26, 27, 30]
        open_hats = [11, 27]
    elif pattern == "halftime_double_hats":
        kicks = [0, 10, 16, 23, 26]
        snares = [8, 24]
        hats = list(range(0, 32, 1))
        open_hats = [14, 30]
    else:
        raise ValueError(f"unknown percussion pattern: {pattern}")

    # Add deterministic seed-specific ghost snare/kick accent
    ghost_step = int(rng.choice([9, 15, 25, 31]))
    for step in kicks:
        off = positions[step] + int(rng.integers(-jitter_samples, jitter_samples + 1))
        vel = 1.0 * rng.uniform(1.0 - vel_jitter, 1.0 + vel_jitter)
        hit = _synth_kick(rng, start_hz=kick_hz * 3.0, end_hz=kick_hz, amp_decay_ms=260.0)
        _add_at(buf, off, vel * hit, wrap=True)
    for step in snares:
        off = positions[step] + int(rng.integers(-jitter_samples, jitter_samples + 1))
        vel = 0.85 * rng.uniform(1.0 - vel_jitter, 1.0 + vel_jitter)
        hit = _synth_snare(rng, body_hz=snare_hz)
        _add_at(buf, off, vel * hit, wrap=True)
    # Soft ghost snare
    _add_at(buf, positions[ghost_step], 0.25 * _synth_snare(rng, body_hz=snare_hz, noise_decay_ms=110.0), wrap=True)
    for step in hats:
        off = positions[step] + int(rng.integers(-jitter_samples // 2, jitter_samples // 2 + 1))
        is_open = step in open_hats
        decay = 160.0 if is_open else 48.0
        accent = 0.42 if is_open else (0.34 if step % 2 == 0 else 0.22)
        vel = accent * rng.uniform(1.0 - vel_jitter, 1.0 + vel_jitter)
        hit = _synth_hi_hat(rng, hp_hz=hat_hp, amp_decay_ms=decay)
        _add_at(buf, off, vel * hit, wrap=True)
    return buf


def _render_percussion_oneshot(profile: DryProfile, rng: np.random.Generator) -> np.ndarray:
    syn = profile.synthesis
    n = profile.expected_frames
    buf = np.zeros(n, dtype=np.float64)
    voice = str(syn["voice"])
    if voice == "kick_drum":
        jitter = rng.uniform(1.0 - float(syn["pitch_jitter_ratio"]), 1.0 + float(syn["pitch_jitter_ratio"]))
        hit = _synth_kick(
            rng,
            start_hz=float(syn["start_hz"]) * jitter,
            end_hz=float(syn["end_hz"]) * jitter,
            pitch_decay_ms=float(syn["pitch_decay_ms"]),
            amp_decay_ms=float(syn["amp_decay_ms"]),
            click_level=float(syn["click_level"]),
            length_s=0.9,
        )
    elif voice == "snare_drum":
        hit = _synth_snare(
            rng,
            body_hz=float(syn["body_hz"]) * rng.uniform(0.97, 1.03),
            body_decay_ms=float(syn["body_decay_ms"]),
            noise_bp_low_hz=float(syn["noise_bp_low_hz"]),
            noise_bp_high_hz=float(syn["noise_bp_high_hz"]),
            noise_decay_ms=float(syn["noise_decay_ms"]),
            noise_mix=float(syn["noise_mix"]),
            length_s=0.8,
        )
    elif voice == "tom_drum":
        jitter = rng.uniform(1.0 - float(syn["pitch_jitter_ratio"]), 1.0 + float(syn["pitch_jitter_ratio"]))
        hit = _synth_kick(
            rng,
            start_hz=float(syn["start_hz"]) * jitter,
            end_hz=float(syn["end_hz"]) * jitter,
            pitch_decay_ms=float(syn["pitch_decay_ms"]),
            amp_decay_ms=float(syn["amp_decay_ms"]),
            click_level=float(syn["click_level"]),
            length_s=1.0,
        )
    elif voice == "closed_hi_hat":
        hit = _synth_hi_hat(
            rng,
            hp_hz=float(syn["hp_hz"]) * rng.uniform(0.96, 1.04),
            band_center_hz=float(syn["band_center_hz"]),
            amp_decay_ms=float(syn["amp_decay_ms"]),
            metallic_mix=float(syn["metallic_mix"]),
            length_s=0.45,
        )
    else:
        raise ValueError(f"unknown percussion voice: {voice}")
    _add_at(buf, 0, hit, wrap=False)
    return buf


def _synth_melodic_note(
    freq_hz: float,
    gate_samples: int,
    syn: dict[str, object],
    rng: np.random.Generator,
    is_pluck: bool,
) -> np.ndarray:
    rel_samples = int(round(SAMPLE_RATE * float(syn["release_ms"]) / 1000.0))
    n = gate_samples + rel_samples + 64
    detune_cents = rng.uniform(-float(syn["detune_cents_jitter"]), float(syn["detune_cents_jitter"]))
    f = freq_hz * (2.0 ** (detune_cents / 1200.0))
    phase0 = rng.uniform(0.0, 1.0)
    saw = _polyblep_saw(f, n, phase0)
    if is_pluck:
        tri = _triangle(f * 2.0, n, (phase0 + 0.25) % 1.0)
        tmix = float(syn["triangle_mix"])
        osc = (1.0 - tmix) * saw + tmix * tri
    else:
        sub_mix = float(syn["sub_mix"])
        sub = np.sin(2.0 * math.pi * (f * 0.5) * np.arange(n, dtype=np.float64) / SAMPLE_RATE)
        osc = (1.0 - sub_mix) * saw + sub_mix * sub

    # Two-band dynamic filter approximation: bright attack envelope + warm body
    cutoff_jitter = rng.uniform(1.0 - float(syn["cutoff_jitter_ratio"]), 1.0 + float(syn["cutoff_jitter_ratio"]))
    base_cut = min(14000.0, max(120.0, float(syn["filter_cutoff_hz"]) * cutoff_jitter))
    bright_cut = min(18000.0, base_cut + float(syn["filter_env_hz"]))
    sos_dark = signal.butter(3, base_cut, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    sos_bright = signal.butter(2, bright_cut, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    dark_sig = signal.sosfilt(sos_dark, osc)
    bright_sig = signal.sosfilt(sos_bright, osc)

    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    f_decay = (float(syn["decay_ms"]) / 1000.0) * (0.65 if is_pluck else 0.85)
    bright_env = np.exp(-t / max(0.015, f_decay))
    filtered = dark_sig + bright_env * (bright_sig - dark_sig)

    amp = _adsr(
        n,
        gate_samples,
        float(syn["attack_ms"]),
        float(syn["decay_ms"]),
        float(syn["sustain"]),
        float(syn["release_ms"]),
    )
    out = filtered * amp
    fade = min(48, n)
    out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out


def _render_melodic_loop(profile: DryProfile, rng: np.random.Generator) -> np.ndarray:
    syn = profile.synthesis
    n = profile.expected_frames
    buf = np.zeros(n, dtype=np.float64)
    is_pluck = profile.instrument_id == "synth_pluck"
    root_midi = int(syn["root_midi"])
    scale = MAJOR_SCALE if str(syn["mode"]) == "major" else MINOR_SCALE
    positions = _step_sample_positions(n, 32, float(syn["swing_ratio"]))
    step_len = n / 32.0

    groove = profile.groove
    if groove == "straight":
        steps = list(range(0, 32, 2))
        gate_steps = 1.6 if not is_pluck else 1.2
    elif groove == "syncopated":
        steps = [0, 3, 6, 8, 11, 14, 16, 19, 22, 24, 27, 30]
        gate_steps = 1.4 if not is_pluck else 1.1
    elif groove == "offbeat":
        steps = [2, 6, 10, 14, 18, 22, 26, 30]
        gate_steps = 1.7
    elif groove == "swung":
        steps = [0, 3, 5, 8, 11, 13, 16, 19, 21, 24, 27, 29]
        gate_steps = 1.1
    elif groove == "halftime":
        steps = [0, 6, 14, 16, 22, 28]
        gate_steps = 3.2 if not is_pluck else 1.6
    else:
        raise ValueError(f"unsupported melodic groove: {groove}")

    # Deterministic key-faithful motif that varies across seeds 300/301/302
    motif_pool = (
        [0, 0, 4, 2, 0, 5, 4, 7],
        [0, 2, 4, 0, 3, 4, 2, 0],
        [0, 4, 2, 5, 0, 4, 7, 4],
    )
    base_degrees = list(motif_pool[int(rng.integers(0, len(motif_pool)))])
    # Anchor bar 1 and bar 2 downbeats on the tonic so key identity stays rock-solid
    for idx, step in enumerate(steps):
        if step in (0, 16):
            deg = 0
        else:
            deg = base_degrees[idx % len(base_degrees)]
            if rng.random() < 0.25:
                deg = int(rng.choice([0, 2, 4, 5, 7]))
        midi = root_midi + scale[deg]
        gate_samples = max(64, int(round(gate_steps * step_len)))
        vel = (1.0 if step in (0, 16) else rng.uniform(0.75, 0.98))
        note = _synth_melodic_note(midi_to_hz(midi), gate_samples, syn, rng, is_pluck=is_pluck)
        _add_at(buf, positions[step], vel * note, wrap=True)
    return buf


def _render_melodic_oneshot(profile: DryProfile, rng: np.random.Generator) -> np.ndarray:
    syn = profile.synthesis
    n = profile.expected_frames
    buf = np.zeros(n, dtype=np.float64)
    is_pluck = profile.instrument_id == "synth_pluck"
    gate_samples = int(round(SAMPLE_RATE * float(syn["note_duration_s"])))
    note = _synth_melodic_note(float(profile.pitch_hz), gate_samples, syn, rng, is_pluck=is_pluck)
    _add_at(buf, 0, note, wrap=False)
    return buf


def render_dry_stem(profile: DryProfile, seed: int, settings: dict[str, object]) -> np.ndarray:
    """Render one deterministic dry stem (float64, 1D, exact expected_frames)."""
    rng = stem_rng(profile.profile_id, seed)
    if profile.instrument_id == "percussion":
        raw = _render_percussion_loop(profile, rng) if profile.form == "loop" else _render_percussion_oneshot(profile, rng)
    else:
        raw = _render_melodic_loop(profile, rng) if profile.form == "loop" else _render_melodic_oneshot(profile, rng)
    if len(raw) != profile.expected_frames:
        raise ValueError(f"dry stem length mismatch for {profile.profile_id}: {len(raw)} != {profile.expected_frames}")
    target_dbfs = float(settings["effect_params"]["dry"]["target_peak_dbfs"])
    return normalize_peak(raw, target_dbfs=target_dbfs)


def _apply_one_shot_fade(x: np.ndarray, fade_ms: float) -> np.ndarray:
    fade_n = min(len(x), int(round(SAMPLE_RATE * fade_ms / 1000.0)))
    if fade_n <= 0:
        return x
    out = x.copy()
    t = np.linspace(0.0, math.pi, fade_n)
    out[-fade_n:] *= 0.5 * (1.0 + np.cos(t))
    return out


def _fold_or_trim(full: np.ndarray, n: int, *, loop_wrap: bool, fade_out_ms: float) -> np.ndarray:
    if loop_wrap:
        out = np.zeros(n, dtype=np.float64)
        for offset in range(0, len(full), n):
            chunk = full[offset : offset + n]
            out[: len(chunk)] += chunk
        return out
    return _apply_one_shot_fade(full[:n], fade_out_ms)


def _apply_hall_reverb(
    dry: np.ndarray, profile: DryProfile, seed: int, params: dict[str, object]
) -> np.ndarray:
    n = len(dry)
    rng = effect_rng(profile.profile_id, seed, "hall_reverb", int(params["ir_seed_offset"]))
    rt60 = float(params["rt60_s"])
    pre_delay = int(round(SAMPLE_RATE * float(params["pre_delay_ms"]) / 1000.0))
    ir_len = int(round(SAMPLE_RATE * min(rt60 * 1.15, 3.5)))
    t = np.arange(ir_len, dtype=np.float64) / SAMPLE_RATE
    decay = np.exp(-6.907755278982137 * t / rt60)
    noise = rng.standard_normal(ir_len) * decay
    sos = signal.butter(2, float(params["damping_hz"]), btype="lowpass", fs=SAMPLE_RATE, output="sos")
    diffuse = signal.sosfilt(sos, noise)

    ir = np.zeros(ir_len + pre_delay, dtype=np.float64)
    # Discrete early hall reflections
    for delay_ms, gain in ((14.0, 0.35), (21.0, -0.28), (31.0, 0.24), (43.0, -0.19)):
        idx = int(round(SAMPLE_RATE * delay_ms / 1000.0))
        if idx < len(ir):
            ir[idx] += gain
    ir[pre_delay : pre_delay + ir_len] += diffuse
    ir /= np.sqrt(np.sum(ir * ir) + 1e-12)

    wet_full = signal.fftconvolve(dry, ir, mode="full")
    wet = _fold_or_trim(
        wet_full,
        n,
        loop_wrap=(profile.form == "loop" and bool(params["loop_wrap"])),
        fade_out_ms=float(params["one_shot_fade_out_ms"]),
    )
    mixed = float(params["dry_mix"]) * dry + float(params["wet_mix"]) * wet
    return match_rms_and_ceiling(mixed, dry, float(params["peak_ceiling_dbfs"]))


def _apply_delay(dry: np.ndarray, profile: DryProfile, params: dict[str, object]) -> np.ndarray:
    n = len(dry)
    if profile.form == "loop":
        delay_s = (60.0 / float(profile.tempo_bpm)) * float(params["loop_subdivision_beats"])
    else:
        delay_s = float(params["one_shot_delay_ms"]) / 1000.0
    delay_samples = max(1, int(round(SAMPLE_RATE * delay_s)))
    feedback = float(params["feedback"])
    sos = signal.butter(2, float(params["feedback_lpf_hz"]), btype="lowpass", fs=SAMPLE_RATE, output="sos")

    num_taps = 10
    full_len = n + delay_samples * num_taps
    wet_full = np.zeros(full_len, dtype=np.float64)
    tap_sig = dry.copy()
    gain = 1.0
    for tap in range(1, num_taps + 1):
        gain *= feedback
        tap_sig = signal.sosfilt(sos, tap_sig)
        start = tap * delay_samples
        wet_full[start : start + n] += gain * tap_sig

    wet = _fold_or_trim(
        wet_full,
        n,
        loop_wrap=(profile.form == "loop" and bool(params["loop_wrap"])),
        fade_out_ms=float(params["one_shot_fade_out_ms"]),
    )
    mixed = float(params["dry_mix"]) * dry + float(params["wet_mix"]) * wet
    return match_rms_and_ceiling(mixed, dry, float(params["peak_ceiling_dbfs"]))


def _apply_low_pass(dry: np.ndarray, profile: DryProfile, params: dict[str, object]) -> np.ndarray:
    cutoff = float(params["cutoff_hz_by_instrument"][profile.instrument_id])
    sos = signal.butter(int(params["order"]), cutoff, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    filtered = signal.sosfilt(sos, dry)
    return match_rms_and_ceiling(filtered, dry, float(params["peak_ceiling_dbfs"]))


def _apply_overdrive(dry: np.ndarray, params: dict[str, object]) -> np.ndarray:
    drive = float(params["drive_gain"])
    sos_dc = signal.butter(2, float(params["dc_block_hz"]), btype="highpass", fs=SAMPLE_RATE, output="sos")
    centered = signal.sosfilt(sos_dc, dry)
    driven = np.tanh(drive * centered) / math.tanh(drive)
    sos_tone = signal.butter(2, float(params["tone_lpf_hz"]), btype="lowpass", fs=SAMPLE_RATE, output="sos")
    toned = signal.sosfilt(sos_tone, driven)
    return match_rms_and_ceiling(toned, dry, float(params["peak_ceiling_dbfs"]))


def apply_effect(
    dry_stem: np.ndarray,
    profile: DryProfile,
    seed: int,
    effect_id: str,
    settings: dict[str, object],
) -> np.ndarray:
    """Apply a frozen RM-007 effect to a dry stem, preserving exact frame count."""
    params = settings["effect_params"][effect_id]
    if effect_id == "dry":
        out = dry_stem.copy()
    elif effect_id == "hall_reverb":
        out = _apply_hall_reverb(dry_stem, profile, seed, params)
    elif effect_id == "delay":
        out = _apply_delay(dry_stem, profile, params)
    elif effect_id == "low_pass":
        out = _apply_low_pass(dry_stem, profile, params)
    elif effect_id == "overdrive":
        out = _apply_overdrive(dry_stem, params)
    else:
        raise ValueError(f"unknown effect_id: {effect_id}")
    if len(out) != len(dry_stem) or not np.isfinite(out).all():
        raise ValueError(f"invalid effect output for {profile.profile_id}:{effect_id}:{seed}")
    return out


def render_stem_variants(
    profile: DryProfile, seed: int, settings: dict[str, object]
) -> dict[str, np.ndarray]:
    """Render one dry stem and derive all five float32 (frames, 1) effect variants."""
    dry = render_dry_stem(profile, seed, settings)
    variants: dict[str, np.ndarray] = {}
    for effect_id in EFFECT_PHRASES:
        audio64 = apply_effect(dry, profile, seed, effect_id, settings)
        audio32 = np.clip(audio64, -1.0, 1.0).astype("<f4").reshape(-1, CHANNELS)
        variants[effect_id] = audio32
    return variants


def encode_wav_float(audio_f32: np.ndarray, sample_rate: int = SAMPLE_RATE) -> bytes:
    """Encode a float32 (frames, channels) array as a deterministic timestamp-free IEEE FLOAT WAV."""
    if audio_f32.ndim != 2 or audio_f32.shape[1] != CHANNELS or not np.isfinite(audio_f32).all():
        raise ValueError("invalid float32 PCM array for WAV encoding")
    pcm = np.ascontiguousarray(audio_f32, dtype="<f4")
    frames, channels = pcm.shape
    pcm_bytes = pcm.tobytes()
    bits_per_sample = 32
    block_align = channels * (bits_per_sample // 8)
    byte_rate = sample_rate * block_align
    # Standard RIFF WAVE IEEE-754 float (format tag 3) with fmt + fact + data chunks (no PEAK timestamp).
    fmt_chunk = struct.pack(
        "<4sIHHIIHHH",
        b"fmt ", 18, 3, channels, sample_rate, byte_rate, block_align, bits_per_sample, 0,
    )
    fact_chunk = struct.pack("<4sII", b"fact", 4, frames)
    data_header = struct.pack("<4sI", b"data", len(pcm_bytes))
    riff_size = 4 + len(fmt_chunk) + len(fact_chunk) + len(data_header) + len(pcm_bytes)
    return struct.pack("<4sI4s", b"RIFF", riff_size, b"WAVE") + fmt_chunk + fact_chunk + data_header + pcm_bytes
