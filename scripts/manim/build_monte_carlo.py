"""
몬테카를로 시뮬레이션 인트로 영상 빌드 (Audio-First 파이프라인)

순서 (scripts/manim 에서 실행):
  1) python build_monte_carlo.py tts
       문장별 Gemini TTS 생성 → 실제 길이(초) 측정 → 타임라인 JSON + 마스터 WAV + SRT
  2) python -m manim render --resolution 1920,1080 --fps 30 --media_dir media \
       monte_carlo_intro.py MonteCarloIntro
  3) python build_monte_carlo.py mux
       ffmpeg 합성 (libx264 / yuv420p / aac 192k / faststart) → content/ko/assets/

Manim 씬의 run_time 은 1) 에서 측정한 타임라인으로만 결정된다 (하드코딩 금지).
문장별 WAV 는 media/audio/<slug>/beats/ 에 캐시되므로, 429 등으로 중단되면 다시 실행하면 이어서 생성한다.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import gemini_tts as tts

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent

SLUG = "monte-carlo-simulation-intro"
VOICE = "Orus"  # 차분하고 단단한 다큐멘터리 보이스
FPS = 30
TEMPO = 1.0  # 원음 속도를 유지해 문장 안 호흡이 눌리지 않도록 한다

LEAD = 0.9  # 첫 문장 전 여백
GAP = 0.85  # 같은 챕터 문장 사이 호흡
CHAPTER_GAP = 1.5  # 챕터 사이 호흡
TAIL = 2.6  # 마지막 문장 뒤 여백
TARGET_RMS_DB = -20.0  # 문장별 음량 통일 기준
PEAK_DB = -1.5

AUDIO_DIR = HERE / "media" / "audio" / SLUG
TIMING_PATH = HERE / "media" / "timing" / f"{SLUG}.json"
SRT_PATH = REPO / "scripts" / "captions" / f"{SLUG}.ko.srt"
VIDEO_PATH = HERE / "media" / "videos" / "monte_carlo_intro" / "1080p30" / "MonteCarloIntro.mp4"
OUT_PATH = REPO / "content" / "ko" / "assets" / f"{SLUG}.mp4"

CHAPTERS = {1: "도입", 2: "작동 원리", 3: "비교 · 성능", 4: "ORE 구조"}


@dataclass(frozen=True)
class Beat:
    id: str
    chapter: int
    say: str  # TTS 에 읽히는 텍스트 (약자는 한글 표기로 발음을 고정)
    caption: str  # 자막에 보이는 텍스트

    def __post_init__(self):
        if not self.caption:
            object.__setattr__(self, "caption", self.say)


BEATS = [
    # ── 01 도입: 왜 필요한가 ──
    Beat("s1", 1, "몬테카를로 시뮬레이션. 오알이 리스크 분석의 핵심 엔진입니다.",
         "몬테카를로 시뮬레이션은 ORE 리스크 분석의 핵심 엔진입니다."),
    Beat("s2", 1, "미래 시장은 한 가지로 정해져 있지 않습니다.", ""),
    Beat("s3", 1, "몬테카를로는 우연을 이용해, 수천 개의 미래 경로를 한꺼번에 그려 냅니다.", ""),
    Beat("s3b", 1, "이 경로들이 모여, 포트폴리오가 겪을 수 있는 리스크의 전체 그림이 됩니다.", ""),
    # ── 02 핵심 작동 원리 ──
    Beat("s4", 2, "먼저, 난수로 금리와 환율, 주식의 미래 경로를 대량으로 생성합니다.", ""),
    Beat("s5", 2, "각 경로와 시점은 수익률 곡선과 변동성 표면으로 바뀌어, 시나리오 시장이 됩니다.", ""),
    Beat("s6", 2, "모든 거래의 미래 가치를 경로와 시간, 거래 축에 쌓으면, 엔피브이 큐브가 완성됩니다.",
         "모든 거래의 미래 가치를 경로 × 시간 × 거래 축에 쌓으면 NPV 큐브가 완성됩니다."),
    # ── 03 비교 · 성능 ──
    Beat("s7", 3, "시나리오가 하나면, 극단적인 손실은 보이지 않습니다.", ""),
    Beat("s8", 3, "기본 천 개의 경로는 분포 전체를 보여 주고, 평균인 이피이와 상위 분위인 피에프이를 냅니다.",
         "기본 1,000개의 경로는 분포 전체를 보여 주고, 평균인 EPE와 상위 분위인 PFE를 냅니다."),
    Beat("s9", 3, "에이에이디 덕분에, 씨브이에이 민감도는 사십팔 초에서 이 초로 줄었습니다.",
         "AAD 덕분에 CVA 민감도는 48초에서 2초로 줄었습니다."),
    # ── 04 ORE 파이프라인 · XML ──
    Beat("s10", 4, "포트폴리오와 시장 데이터를, 시뮬레이션 닷 엑스엠엘과 함께 엔진에 넣습니다.",
         "포트폴리오와 시장 데이터를 simulation.xml과 함께 엔진에 넣습니다."),
    Beat("s11", 4, "파라미터, 크로스 에셋 모델, 마켓 세 블록이 경로 수와 모형, 시장 구성을 정합니다.",
         "Parameters · CrossAssetModel · Market 세 블록이 경로 수와 모형, 시장 구성을 정합니다."),
    Beat("s12", 4, "완성된 엔피브이 큐브는, 익스포저와 엑스브이에이 계산의 입력이 됩니다.",
         "완성된 NPV 큐브는 익스포저와 XVA 계산의 입력이 됩니다."),
]


# ── 오디오 ────────────────────────────────────────────────────────────────

def normalize(samples: np.ndarray) -> np.ndarray:
    """문장별 음량을 RMS 기준으로 통일하고 peak 를 제한한다"""
    rms = np.sqrt(np.mean((samples.astype(np.float64) / 32768) ** 2)) or 1e-9
    gain = 10 ** (TARGET_RMS_DB / 20) / rms
    gain = min(gain, 10 ** (PEAK_DB / 20) / (np.max(np.abs(samples)) / 32768 or 1e-9))
    return np.clip(samples * gain, -32768, 32767).astype(np.int16)


def estimate_seconds(text: str) -> float:
    """TTS 없이 레이아웃 검수용 타임라인을 만들 때 쓰는 대략한 길이 (한글 음절 기준)"""
    syllables = sum(1 for ch in text if ch.isalnum())
    return syllables / 4.5 / TEMPO + 0.35


def synthesize_beats(force: bool) -> dict[str, np.ndarray]:
    """문장별로 TTS 를 생성(캐시)하고, 속도를 조정한 뒤 앞뒤 무음을 제거한 샘플을 반환"""
    beats_dir = AUDIO_DIR / "beats"
    out = {}
    for i, beat in enumerate(BEATS, start=1):
        path = beats_dir / f"{beat.id}.wav"
        if force or not path.exists():
            print(f"[{i:2d}/{len(BEATS)}] TTS 생성 {beat.id}: {beat.say}")
            try:
                tts.synthesize(beat.say, path, voice=VOICE)
            except tts.TtsRateLimited as e:
                sys.exit(
                    "\nGemini TTS 가 429 를 반환했습니다 (프로젝트 지출 한도 스로틀).\n"
                    f"  서버 메시지: {e}\n"
                    "  잠시 후 같은 명령을 다시 실행하면 이미 생성한 문장은 건너뛰고 이어서 생성합니다.\n"
                )
        else:
            print(f"[{i:2d}/{len(BEATS)}] 캐시 사용   {beat.id}")
        out[beat.id] = normalize(tts.trim(tts.tempo(path, TEMPO)))
    return out


def build_timeline(lengths: dict[str, float], estimated: bool) -> dict:
    """측정/추정 길이를 문장 사이·챕터 사이 여백에 맞춰 절대 시각으로 배치한다"""
    beats, chapters, t = {}, {}, LEAD
    for i, beat in enumerate(BEATS):
        if i > 0:
            t += CHAPTER_GAP if BEATS[i - 1].chapter != beat.chapter else GAP
        start, end = t, t + lengths[beat.id]
        beats[beat.id] = {"chapter": beat.chapter, "start": round(start, 3), "end": round(end, 3), "caption": beat.caption}
        ch = chapters.setdefault(beat.chapter, {"title": CHAPTERS[beat.chapter], "start": start, "end": end})
        ch["end"] = end
        t = end
    speech_end = t
    duration = int(np.ceil((speech_end + TAIL) * FPS)) / FPS  # 프레임 단위로 맞춘다
    return {
        "slug": SLUG, "voice": None if estimated else VOICE, "estimated": estimated, "fps": FPS,
        "duration": round(duration, 4), "speech_end": round(speech_end, 3),
        "chapters": {str(k): {**v, "start": round(v["start"], 3), "end": round(v["end"], 3)} for k, v in chapters.items()},
        "beats": beats,
    }


def write_master(timeline: dict, samples: dict[str, np.ndarray]) -> Path:
    """문장 샘플을 타임라인 시작 시각에 배치한 마스터 트랙 (24kHz mono)"""
    master = np.zeros(int(round(timeline["duration"] * tts.RATE)), dtype=np.int32)
    for beat_id, s in samples.items():
        start = int(round(timeline["beats"][beat_id]["start"] * tts.RATE))
        master[start:start + s.size] += s  # 겹치는 문장은 없지만 덧셈으로 배치
    master = np.clip(master, -32768, 32767).astype(np.int16)
    path = AUDIO_DIR / "master.wav"
    tts.write_wav(master, path)
    return path


def fmt_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(timeline: dict) -> None:
    lines = []
    for i, beat in enumerate(BEATS, start=1):
        b = timeline["beats"][beat.id]
        lines += [str(i), f"{fmt_srt(b['start'])} --> {fmt_srt(b['end'])}", beat.caption, ""]
    SRT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SRT_PATH.write_text("\n".join(lines), encoding="utf-8")


# ── 명령 ──────────────────────────────────────────────────────────────────

def cmd_tts(force: bool) -> None:
    samples = synthesize_beats(force)
    lengths = {k: tts.seconds(v) for k, v in samples.items()}
    timeline = build_timeline(lengths, estimated=False)
    master = write_master(timeline, samples)
    TIMING_PATH.parent.mkdir(parents=True, exist_ok=True)
    TIMING_PATH.write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    write_srt(timeline)
    print()
    for beat in BEATS:
        b = timeline["beats"][beat.id]
        print(f"  {beat.id:4s} ch{b['chapter']} {b['start']:6.2f} → {b['end']:6.2f}  ({b['end'] - b['start']:4.2f}s)")
    for k, ch in timeline["chapters"].items():
        print(f"  챕터 {k} {ch['title']}: {ch['start']:6.2f} → {ch['end']:6.2f}  ({ch['end'] - ch['start']:4.2f}s)")
    print(f"\n  총 길이 {timeline['duration']:.2f}s (발화 {timeline['speech_end']:.2f}s + 여백, tempo {TEMPO})")
    print(f"  타임라인 {TIMING_PATH}\n  마스터   {master}\n  자막     {SRT_PATH}")


def cmd_estimate() -> None:
    timeline = build_timeline({b.id: estimate_seconds(b.say) for b in BEATS}, estimated=True)
    TIMING_PATH.parent.mkdir(parents=True, exist_ok=True)
    TIMING_PATH.write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"추정 타임라인 (레이아웃 검수용) 작성: {TIMING_PATH}  총 {timeline['duration']:.2f}s")


def cmd_mux() -> None:
    timeline = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    if timeline.get("estimated"):
        sys.exit("타임라인이 추정값입니다. 먼저 `python build_monte_carlo.py tts` 로 실제 오디오를 생성하세요.")
    if not VIDEO_PATH.exists():
        sys.exit(f"렌더 결과가 없습니다: {VIDEO_PATH}")
    ff = tts.ffmpeg_exe()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    # 브라우저 스트리밍 호환: H.264 / yuv420p / AAC 192k / faststart
    cmd = [
        ff, "-y", "-loglevel", "error", "-stats",
        "-i", str(VIDEO_PATH), "-i", str(AUDIO_DIR / "master.wav"),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(OUT_PATH),
    ]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)
    print(f"\n완성: {OUT_PATH}  ({OUT_PATH.stat().st_size / 1e6:.1f} MB, {timeline['duration']:.2f}s)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["tts", "estimate", "mux"])
    ap.add_argument("--force", action="store_true", help="tts: 캐시를 무시하고 모든 문장을 다시 생성")
    args = ap.parse_args()
    if args.command == "tts":
        cmd_tts(args.force)
    elif args.command == "estimate":
        cmd_estimate()
    else:
        cmd_mux()


if __name__ == "__main__":
    main()
