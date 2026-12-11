"""Cinema-grade audio mixer implementing Vocals->Music->SFX hierarchy, J/L-cuts, pre-twist silence, and -14 LUFS mastering."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np

from studio_engine.production.music_foley_synthesizer import (
    SAMPLE_RATE,
    synthesize_foley_cue,
    synthesize_hook_riser,
    synthesize_music_stem,
    synthesize_room_tone,
)


def _read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    if sr != SAMPLE_RATE:
        raise ValueError(f"Expected {SAMPLE_RATE} Hz WAV at {path}, got {sr}")
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch == 1:
        return np.stack([arr, arr], axis=1)
    return arr.reshape(-1, 2)


def _write_wav_stereo(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(data, -0.99, 0.99) * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def _two_pass_loudnorm(src_wav: Path, dst_wav: Path, target_i: float = -14.0) -> dict[str, Any]:
    """Run FFmpeg two-pass EBU R128 loudness normalization to exact -14.0 LUFS."""
    pass1 = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "info",
            "-i",
            str(src_wav),
            "-af",
            f"loudnorm=I={target_i}:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{[\s\S]*?\"input_i\"[\s\S]*?\}", pass1.stderr)
    if not m:
        raise RuntimeError("Could not parse loudnorm pass-1 JSON stats")
    stats = json.loads(m.group(0))

    filt = (
        f"loudnorm=I={target_i}:TP=-1.5:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src_wav), "-af", filt, "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(dst_wav)],
        check=True,
    )
    return stats


def _sculpt_vocal_track(src_wav: Path, dst_wav: Path) -> None:
    """Apply Blueprint vocal EQ & gentle compression: <80Hz HPF, 280Hz cut, 3.2kHz presence boost."""
    af = (
        "highpass=f=80,"
        "equalizer=f=280:t=q:w=1.2:g=-3.0,"
        "equalizer=f=3200:t=q:w=1.1:g=2.5,"
        "acompressor=threshold=-18dB:ratio=2.8:attack=12:release=140:makeup=2dB"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(src_wav), "-af", af, "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(dst_wav)],
        check=True,
    )


def master_episode_audio(timed_script: dict[str, Any], work_dir: Path, out_wav: Path, is_short: bool = False) -> Path:
    total_dur = float(timed_script["total_duration_sec"]) + 0.75
    n_samples = int(total_dur * SAMPLE_RATE)

    # 1. Place all vocal beats cleanly onto timeline
    vocals = np.zeros((n_samples, 2), dtype=np.float32)
    vo_activity = np.zeros(n_samples, dtype=np.float32)
    for scene in timed_script["scenes"]:
        for beat in scene["beats"]:
            w = _read_wav_stereo(Path(beat["audio_wav"]))
            idx0 = int(float(beat["start_sec"]) * SAMPLE_RATE)
            idx1 = min(n_samples, idx0 + len(w))
            vocals[idx0:idx1] += w[: idx1 - idx0]
            vo_activity[idx0:idx1] = 1.0

    raw_vo_wav = work_dir / ("raw_vo_short.wav" if is_short else "raw_vo_main.wav")
    sculpted_vo_wav = work_dir / ("sculpt_vo_short.wav" if is_short else "sculpt_vo_main.wav")
    _write_wav_stereo(raw_vo_wav, vocals)
    _sculpt_vocal_track(raw_vo_wav, sculpted_vo_wav)
    vocals_clean = _read_wav_stereo(sculpted_vo_wav)

    # 2. Synthesize modular music stems & room tone
    stems_dir = work_dir / "stems"
    stem_names = ["curiosity_pulse", "investigative_tension", "intimate_piano", "climactic_bloom"]
    stems = {
        name: _read_wav_stereo(synthesize_music_stem(name, total_dur + 2.0, stems_dir / f"{name}.wav"))[:n_samples]
        for name in stem_names
    }
    room_tone = _read_wav_stereo(synthesize_room_tone(total_dur + 2.0, stems_dir / "room_tone.wav"))[:n_samples]
    hook_riser = _read_wav_stereo(synthesize_hook_riser(3.0, stems_dir / "hook_riser.wav"))

    # 3. Sequence music stems with J-cuts (0.4s lead) & strict silence drops before twists
    music_bed = np.zeros((n_samples, 2), dtype=np.float32)
    ambience_bed = room_tone * 0.40
    sfx_bed = np.zeros((n_samples, 2), dtype=np.float32)

    # Add 0-3s opening hook audio riser
    r_len = min(len(hook_riser), n_samples)
    sfx_bed[:r_len] += hook_riser[:r_len] * 0.42

    j_cut_samples = int(0.40 * SAMPLE_RATE)
    fade_samples = int(0.60 * SAMPLE_RATE)

    for s_idx, scene in enumerate(timed_script["scenes"]):
        s0 = int(float(scene["start_sec"]) * SAMPLE_RATE)
        s1 = min(n_samples, int(float(scene["end_sec"]) * SAMPLE_RATE))
        pre_sil = int(float(scene.get("pre_twist_silence_sec", 0.0)) * SAMPLE_RATE)
        stem_name = scene.get("music_stem", "curiosity_pulse")

        # Lead-in with J-cut unless a pre-twist silence drop is active
        in_idx = max(0, s0 + pre_sil - (0 if pre_sil > 0 else j_cut_samples))
        out_idx = min(n_samples, s1)
        if out_idx > in_idx and stem_name in stems:
            seg = stems[stem_name][in_idx:out_idx].copy()
            fi = min(fade_samples, len(seg) // 3)
            if fi > 0:
                seg[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
                seg[-fi:] *= np.linspace(1.0, 0.0, fi)[:, None]
            music_bed[in_idx:out_idx] += seg

        # Hard total silence drop for dramatic twist moments (1-2 seconds!)
        if pre_sil > 0:
            sil_end = min(n_samples, s0 + pre_sil)
            music_bed[s0:sil_end] = 0.0
            ambience_bed[s0:sil_end] = 0.0

        # Place scene Foley cues
        for c_i, cue in enumerate(scene.get("foley_cues", [])):
            cue_wav = synthesize_foley_cue(cue, stems_dir / f"foley_{cue}.wav")
            fw = _read_wav_stereo(cue_wav)
            f_pos = min(n_samples - 1, s0 + pre_sil + int(c_i * 1.4 * SAMPLE_RATE))
            f_end = min(n_samples, f_pos + len(fw))
            sfx_bed[f_pos:f_end] += fw[: f_end - f_pos] * 0.42

    # 4. Smooth ducking envelope: Vocals -> Music -> SFX hierarchy
    # Smooth vo_activity over 0.25s window so ducking never pumps harshly
    win = int(0.25 * SAMPLE_RATE)
    kernel = np.ones(win, dtype=np.float32) / win
    smooth_vo = np.convolve(vo_activity, kernel, mode="same")
    duck_gain = (0.34 - 0.18 * smooth_vo)[:, None]

    premaster = vocals_clean * 1.05 + music_bed * duck_gain + ambience_bed * 0.45 + sfx_bed * 0.70
    premaster_wav = work_dir / ("premaster_short.wav" if is_short else "premaster_main.wav")
    _write_wav_stereo(premaster_wav, premaster)

    # 5. Two-pass EBU R128 loudness mastering to exact -14.0 LUFS
    _two_pass_loudnorm(premaster_wav, out_wav, target_i=-14.0)
    return out_wav


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Master Episode Audio to -14 LUFS with modular stems & Foley")
    parser.add_argument("episode_dir", type=Path, help="Episode directory containing av_script_timed.json")
    args = parser.parse_args(argv)

    work_dir = args.episode_dir / "audio_beats"
    main_timed = json.loads((args.episode_dir / "av_script_timed.json").read_text(encoding="utf-8"))
    out_main = args.episode_dir / "output" / "master_audio_14lufs.wav"
    master_episode_audio(main_timed, work_dir, out_main, is_short=False)

    res: dict[str, Any] = {"main_master_wav": str(out_main)}
    short_timed_path = args.episode_dir / "short_script_timed.json"
    if short_timed_path.is_file():
        short_timed = json.loads(short_timed_path.read_text(encoding="utf-8"))
        out_short = args.episode_dir / "output" / "short_audio_14lufs.wav"
        master_episode_audio(short_timed, work_dir, out_short, is_short=True)
        res["short_master_wav"] = str(out_short)

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
