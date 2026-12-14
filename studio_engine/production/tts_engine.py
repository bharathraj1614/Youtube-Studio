"""Neural TTS synthesis engine with exact timing calibration and 24-FPS RMS lip-sync envelopes."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import edge_tts
import numpy as np

SPEAKER_VOICE_MAP = {
    "narrator": "en-US-AndrewMultilingualNeural",
    "reynard": "en-US-EricNeural",
    "aldous": "en-US-ChristopherNeural",
    "pip": "en-US-GuyNeural",
    "aurelius": "en-US-BrianNeural",
    "mira": "en-US-AriaNeural",
    "archon": "en-US-BrianNeural",
}

PACING_RATE_MAP = {
    "accelerated": "+6%",
    "standard": "+2%",
    "decelerated": "-9%",
    "short": "+12%",
}


def _wav_duration_and_rms(wav_path: Path, fps: int = 24) -> tuple[float, list[float]]:
    """Read mono/stereo 16-bit WAV and return (duration_sec, per-frame normalized RMS [0..1])."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        n_ch = wf.getnchannels()
        raw = wf.readframes(n_frames)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if n_ch > 1:
        samples = samples.reshape(-1, n_ch).mean(axis=1)
    dur = len(samples) / float(sr)
    total_video_frames = max(1, int(np.ceil(dur * fps)))
    hop = max(1, int(sr / fps))
    rms_list: list[float] = []
    for f in range(total_video_frames):
        seg = samples[f * hop : (f + 1) * hop]
        val = float(np.sqrt(np.mean(seg * seg))) if len(seg) > 0 else 0.0
        rms_list.append(min(1.0, round(val * 4.2, 3)))
    return dur, rms_list


def _ffmpeg_to_wav(src_audio: Path, dst_wav: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(src_audio),
            "-ar",
            "44100",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(dst_wav),
        ],
        check=True,
    )


async def _synth_edge_tts(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def _synth_espeak_fallback(text: str, rate_wpm: int, dst_wav: Path) -> None:
    tmp_raw = dst_wav.with_suffix(".raw.wav")
    subprocess.run(
        ["espeak-ng", "-s", str(rate_wpm), "-w", str(tmp_raw), text],
        check=True,
    )
    _ffmpeg_to_wav(tmp_raw, dst_wav)
    if tmp_raw.exists():
        tmp_raw.unlink()


async def _synthesize_beat(
    beat: dict[str, Any],
    pacing_mode: str,
    out_dir: Path,
    sem: asyncio.Semaphore,
) -> dict[str, Any]:
    beat_id = beat["beat_id"]
    wav_path = out_dir / f"{beat_id}.wav"
    mp3_path = out_dir / f"{beat_id}.mp3"

    speaker = str(beat.get("speaker", "narrator")).lower()
    voice = SPEAKER_VOICE_MAP.get(speaker, SPEAKER_VOICE_MAP["narrator"])
    rate = PACING_RATE_MAP.get(pacing_mode, "+2%")
    text = beat["narration"].strip()

    async with sem:
        if not wav_path.exists():
            # Optional external ElevenLabs hook if configured
            xi_key = os.environ.get("ELEVENLABS_API_KEY")
            if xi_key and os.environ.get("USE_ELEVENLABS") == "1":
                pass  # Hook preserved for optional future ElevenLabs API usage
            try:
                for attempt in range(3):
                    try:
                        await _synth_edge_tts(text, voice, rate, mp3_path)
                        _ffmpeg_to_wav(mp3_path, wav_path)
                        break
                    except Exception:
                        if attempt == 2:
                            raise
                        await asyncio.sleep(1.0 + attempt)
            except Exception:
                _synth_espeak_fallback(text, 148 if pacing_mode != "decelerated" else 134, wav_path)

    dur, rms = _wav_duration_and_rms(wav_path, fps=24)
    out_beat = dict(beat)
    out_beat["audio_wav"] = str(wav_path)
    out_beat["measured_speech_sec"] = round(dur, 4)
    out_beat["measured_duration_sec"] = round(dur, 4)
    out_beat["rms_24fps"] = rms
    return out_beat


async def process_script_tts(script_path: Path, beats_dir: Path, timed_out_path: Path, default_pacing: str | None = None) -> dict[str, Any]:
    data = json.loads(script_path.read_text(encoding="utf-8"))
    beats_dir.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(4)

    timed_scenes = []
    cur_t = 0.0
    for scene in data["scenes"]:
        pre_silence = float(scene.get("pre_twist_silence_sec", 0.0))
        scene_start = cur_t
        cur_t += pre_silence

        pmode = default_pacing or scene.get("pacing_mode", "standard")
        tasks = [_synthesize_beat(b, pmode, beats_dir, sem) for b in scene["beats"]]
        timed_beats = await asyncio.gather(*tasks)

        new_beats = []
        for tb in timed_beats:
            pb = float(tb.get("pause_before_sec", 0.0))
            pa = float(tb.get("pause_after_sec", 0.0))
            cur_t += pb
            tb["start_sec"] = round(cur_t, 4)
            cur_t += tb["measured_speech_sec"]
            tb["end_sec"] = round(cur_t, 4)
            cur_t += pa
            new_beats.append(tb)

        new_scene = dict(scene)
        new_scene["start_sec"] = round(scene_start, 4)
        new_scene["end_sec"] = round(cur_t, 4)
        new_scene["duration_sec"] = round(cur_t - scene_start, 4)
        new_scene["beats"] = new_beats
        timed_scenes.append(new_scene)

    out_data = dict(data)
    out_data["total_duration_sec"] = round(cur_t, 4)
    out_data["scenes"] = timed_scenes
    timed_out_path.write_text(json.dumps(out_data, indent=2), encoding="utf-8")
    return out_data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Synthesize expressive neural TTS and calibrate script timing")
    parser.add_argument("av_script", type=Path, help="Path to av_script.json")
    parser.add_argument("--short", type=Path, default=None, help="Optional path to short_script.json")
    parser.add_argument("--out-dir", type=Path, required=True, help="Episode root directory")
    args = parser.parse_args(argv)

    beats_dir = args.out_dir / "audio_beats"
    timed_main = args.out_dir / "av_script_timed.json"
    res_main = asyncio.run(process_script_tts(args.av_script, beats_dir / "main", timed_main))

    summary: dict[str, Any] = {
        "main_duration_sec": res_main["total_duration_sec"],
        "main_scenes": len(res_main["scenes"]),
    }
    if args.short and args.short.is_file():
        timed_short = args.out_dir / "short_script_timed.json"
        res_short = asyncio.run(process_script_tts(args.short, beats_dir / "short", timed_short, default_pacing="short"))
        summary["short_duration_sec"] = res_short["total_duration_sec"]

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
