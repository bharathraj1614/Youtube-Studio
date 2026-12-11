"""Procedural synthesizer for the 4 ownable modular music stems, room tone, riser, and stereo Foley."""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

SAMPLE_RATE = 44100


def _write_stereo_wav(path: Path, stereo: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(stereo, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _lowpass(sig: np.ndarray, cutoff: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    b, a = butter(3, min(cutoff / (0.5 * sr), 0.95), btype="low")
    return lfilter(b, a, sig)


def _highpass(sig: np.ndarray, cutoff: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    b, a = butter(2, max(cutoff / (0.5 * sr), 0.001), btype="high")
    return lfilter(b, a, sig)


def synthesize_music_stem(stem_name: str, duration_sec: float, out_path: Path) -> Path:
    """Synthesize warm, musical, loop-friendly stereo stems modeled on Kurzgesagt/LEMMiNO scores."""
    n = int(duration_sec * SAMPLE_RATE)
    t = np.linspace(0.0, duration_sec, n, endpoint=False)
    rng = np.random.default_rng(abs(hash(stem_name)) % (2**31))

    if stem_name == "curiosity_pulse":
        # D minor / Dorian marimba + warm sub pulse @ 112 BPM
        beat = 60.0 / 112.0
        notes = [293.66, 349.23, 440.00, 523.25, 440.00, 349.23, 392.00, 329.63]
        sig_l = np.zeros(n, dtype=np.float32)
        sig_r = np.zeros(n, dtype=np.float32)
        step = beat * 0.5
        k = 0
        pos = 0.0
        while pos < duration_sec:
            idx0 = int(pos * SAMPLE_RATE)
            dur_note = min(0.45, duration_sec - pos)
            m = int(dur_note * SAMPLE_RATE)
            if m <= 10:
                break
            nt = np.linspace(0.0, dur_note, m, endpoint=False)
            freq = notes[k % len(notes)]
            env = np.exp(-nt * 9.0) * (1.0 - np.exp(-nt * 220.0))
            tone = (np.sin(2 * np.pi * freq * nt) + 0.35 * np.sin(4 * np.pi * freq * nt)) * env * 0.22
            pan = 0.35 if (k % 2 == 0) else 0.65
            sig_l[idx0 : idx0 + m] += tone * (1.0 - pan)
            sig_r[idx0 : idx0 + m] += tone * pan
            pos += step
            k += 1
        pad = 0.14 * np.sin(2 * np.pi * 73.42 * t) + 0.08 * np.sin(2 * np.pi * 110.0 * t)
        pad *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.12 * t)
        stereo = np.stack([_lowpass(sig_l + pad, 3400), _lowpass(sig_r + pad, 3400)], axis=1)

    elif stem_name == "investigative_tension":
        # Dark LEMMiNO-style brooding bass drone + subtle felt clock pulse
        drone = (
            0.22 * np.sin(2 * np.pi * 55.0 * t)
            + 0.15 * np.sin(2 * np.pi * 82.41 * t + 0.3 * np.sin(2 * np.pi * 0.08 * t))
            + 0.08 * np.sin(2 * np.pi * 110.0 * t)
        )
        # Felt tick every 0.75s
        ticks_l = np.zeros(n, dtype=np.float32)
        ticks_r = np.zeros(n, dtype=np.float32)
        pos = 0.0
        k = 0
        while pos < duration_sec:
            idx0 = int(pos * SAMPLE_RATE)
            m = min(int(0.08 * SAMPLE_RATE), n - idx0)
            nt = np.linspace(0.0, m / SAMPLE_RATE, m, endpoint=False)
            tick = np.sin(2 * np.pi * (920 if k % 2 == 0 else 740) * nt) * np.exp(-nt * 65.0) * 0.11
            if k % 2 == 0:
                ticks_l[idx0 : idx0 + m] += tick
            else:
                ticks_r[idx0 : idx0 + m] += tick
            pos += 0.75
            k += 1
        stereo = np.stack([_lowpass(drone, 950) + ticks_l, _lowpass(drone, 950) + ticks_r], axis=1)

    elif stem_name == "intimate_piano":
        # Warm Rhodes / felt piano chord progression (Dm9 -> Bbmaj7 -> F -> Csus4)
        chords = [
            [146.83, 220.00, 261.63, 329.63],
            [116.54, 174.61, 220.00, 293.66],
            [174.61, 220.00, 261.63, 349.23],
            [130.81, 196.00, 261.63, 349.23],
        ]
        sig_l = np.zeros(n, dtype=np.float32)
        sig_r = np.zeros(n, dtype=np.float32)
        bar_sec = 3.2
        k = 0
        pos = 0.0
        while pos < duration_sec:
            idx0 = int(pos * SAMPLE_RATE)
            dur_bar = min(bar_sec, duration_sec - pos)
            m = int(dur_bar * SAMPLE_RATE)
            nt = np.linspace(0.0, dur_bar, m, endpoint=False)
            env = np.exp(-nt * 0.9) * (1.0 - np.exp(-nt * 35.0))
            chord_sig = sum(np.sin(2 * np.pi * f * nt) + 0.18 * np.sin(4 * np.pi * f * nt) for f in chords[k % len(chords)]) * env * 0.07
            sig_l[idx0 : idx0 + m] += chord_sig * 0.95
            sig_r[idx0 : idx0 + m] += chord_sig * 1.05
            pos += bar_sec
            k += 1
        stereo = np.stack([_lowpass(sig_l, 2200), _lowpass(sig_r, 2200)], axis=1)

    else:  # climactic_bloom
        # Wide warm harmonic swell (strings + soft warm fifths)
        swell = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t)
        voices_l = (
            0.16 * np.sin(2 * np.pi * 73.42 * t)
            + 0.14 * np.sin(2 * np.pi * 146.83 * t)
            + 0.11 * np.sin(2 * np.pi * 220.12 * t)
            + 0.09 * np.sin(2 * np.pi * 293.66 * t)
        ) * swell
        voices_r = (
            0.16 * np.sin(2 * np.pi * 73.42 * t + 0.2)
            + 0.14 * np.sin(2 * np.pi * 146.95 * t)
            + 0.11 * np.sin(2 * np.pi * 219.88 * t)
            + 0.09 * np.sin(2 * np.pi * 329.63 * t)
        ) * swell
        noise = _lowpass(rng.normal(0.0, 0.015, n), 1800) * swell
        stereo = np.stack([_lowpass(voices_l + noise, 2800), _lowpass(voices_r + noise, 2800)], axis=1)

    _write_stereo_wav(out_path, stereo)
    return out_path


def synthesize_room_tone(duration_sec: float, out_path: Path) -> Path:
    n = int(duration_sec * SAMPLE_RATE)
    rng = np.random.default_rng(2026)
    pinkish = _lowpass(rng.normal(0.0, 0.012, n), 420)
    pinkish = _highpass(pinkish, 45)
    stereo = np.stack([pinkish, np.roll(pinkish, 130)], axis=1) * 0.45
    _write_stereo_wav(out_path, stereo)
    return out_path


def synthesize_hook_riser(duration_sec: float, out_path: Path) -> Path:
    n = int(duration_sec * SAMPLE_RATE)
    t = np.linspace(0.0, duration_sec, n, endpoint=False)
    freq = 90.0 * (4.5 ** (t / max(duration_sec, 0.1)))
    phase = 2 * np.pi * np.cumsum(freq) / SAMPLE_RATE
    env = (t / max(duration_sec, 0.1)) ** 1.7 * np.exp(-np.maximum(0.0, t - (duration_sec - 0.15)) * 18.0)
    sig = (np.sin(phase) * 0.22 + np.random.default_rng(7).normal(0, 0.05, n)) * env
    stereo = np.stack([_lowpass(sig, 2400), _lowpass(sig, 2600)], axis=1)
    _write_stereo_wav(out_path, stereo)
    return out_path


def synthesize_foley_cue(cue_name: str, out_path: Path) -> Path:
    """Synthesize crisp stereo-panned Foley textures (0.35s-0.65s)."""
    rng = np.random.default_rng(abs(hash(cue_name)) % (2**31))
    if cue_name == "switch_click":
        dur = 0.22
        n = int(dur * SAMPLE_RATE)
        t = np.linspace(0.0, dur, n, endpoint=False)
        sig = np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 95) * 0.38
        sig += _highpass(rng.normal(0, 0.2, n), 1200) * np.exp(-t * 110)
        stereo = np.stack([sig * 0.8, sig * 1.1], axis=1)
    elif cue_name == "stamp_impact":
        dur = 0.45
        n = int(dur * SAMPLE_RATE)
        t = np.linspace(0.0, dur, n, endpoint=False)
        thud = np.sin(2 * np.pi * (120 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 14) * 0.48
        snap = _lowpass(rng.normal(0, 0.16, n), 1600) * np.exp(-t * 40)
        stereo = np.stack([thud + snap * 0.9, thud + snap * 1.1], axis=1)
    elif cue_name == "map_ping":
        dur = 0.55
        n = int(dur * SAMPLE_RATE)
        t = np.linspace(0.0, dur, n, endpoint=False)
        sig = (np.sin(2 * np.pi * 880 * t) + 0.4 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 8.5) * 0.25
        stereo = np.stack([sig * 1.15, sig * 0.85], axis=1)
    else:  # paper_slide / chalk_draw
        dur = 0.50
        n = int(dur * SAMPLE_RATE)
        t = np.linspace(0.0, dur, n, endpoint=False)
        env = np.sin(np.pi * t / dur) ** 1.3
        noise = _highpass(_lowpass(rng.normal(0, 0.18, n), 3800), 650) * env
        stereo = np.stack([noise * (1.2 - 0.4 * t / dur), noise * (0.8 + 0.4 * t / dur)], axis=1)
    _write_stereo_wav(out_path, stereo)
    return out_path
