"""
Gemini TTS 헬퍼 (ORE Wiki 개념 브리핑 영상용)

- synthesize(): 문장 하나를 WAV로 생성
- read_wav(): WAV를 읽어 int16 샘플 배열로 반환
- trim(): 앞뒤 무음을 제거해 실제 발화 구간만 반환
- write_wav(): 샘플 배열을 16-bit mono WAV로 저장

사용 모델은 gemini-3.8-flash-tts (Interactions API, v1beta 필수).
API 키는 환경 변수 GEMINI_API_KEY 에서 읽는다 (코드에 적지 않는다).
"""

from __future__ import annotations

import base64
import io
import subprocess
import wave
from pathlib import Path

import numpy as np
from google import genai

TTS_MODEL = "gemini-3.8-flash-tts"
RATE = 24000  # Gemini TTS 출력 샘플레이트
# 챕터마다 같은 문자열을 재사용해야 톤이 일관되게 유지된다
STYLE = "calm, confident documentary narration"

_client = None


class TtsRateLimited(RuntimeError):
    """프로젝트 지출 한도 등으로 API 가 429 를 반환한 경우 (SDK 가 자동 재시도하며 멈춰 있지 않도록 즉시 중단)"""


def client() -> genai.Client:
    global _client
    if _client is None:
        # TTS 모델은 v1beta 에만 있다 (v1 이면 404)
        _client = genai.Client(http_options={"api_version": "v1beta"})
    return _client


def synthesize(text: str, out_path: Path, voice: str = "Charon") -> np.ndarray:
    """문장 하나를 생성해 out_path 에 WAV로 저장하고 샘플 배열을 반환"""
    try:
        interaction = client().interactions.create(
            model=TTS_MODEL,
            input=[{
                "type": "user_input",
                "content": [{
                    "type": "text",
                    "text": text,
                    "annotations": [{"type": "speech_metadata", "style": STYLE}],
                }],
            }],
            response_format={"type": "audio"},
            generation_config={"speech_config": [{"voice": voice}]},
        )
    except Exception as e:
        if "429" in str(e) or "too_many_requests" in str(e):
            raise TtsRateLimited(str(e)) from e
        raise
    # output_audio.data 는 base64 문자열 (WAV 24kHz mono 16-bit)
    samples = read_wav(io.BytesIO(base64.b64decode(interaction.output_audio.data)))
    write_wav(samples, out_path)
    return samples


def read_wav(source) -> np.ndarray:
    """WAV 바이트 스트림이나 파일 경로를 int16 mono 24kHz 샘플 배열로 변환"""
    with wave.open(source if hasattr(source, "read") else str(source), "rb") as wf:
        assert wf.getframerate() == RATE, f"unexpected rate {wf.getframerate()}"
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).copy()


def write_wav(samples: np.ndarray, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(RATE)
        wf.writeframes(np.asarray(samples, dtype=np.int16).tobytes())


def trim(samples: np.ndarray, thresh_db: float = -45.0, pad: float = 0.05) -> np.ndarray:
    """앞뒤 무음 제거 (10ms RMS 가 peak 대비 thresh_db 미만인 구간), 양 끝에 pad 초 확보"""
    if samples.size == 0:
        return samples
    peak = float(np.max(np.abs(samples))) or 1.0
    win = RATE // 100
    n = samples.size // win
    frames = samples[: n * win].reshape(n, win).astype(np.float64)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    voiced = np.flatnonzero(20 * np.log10((rms + 1e-9) / peak) > thresh_db)
    if voiced.size == 0:
        return samples
    a = max(0, voiced[0] * win - int(pad * RATE))
    b = min(samples.size, (voiced[-1] + 1) * win + int(pad * RATE))
    return samples[a:b]


def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def tempo(source: Path, factor: float) -> np.ndarray:
    """발화 속도만 factor 배 빠르게 한다 (피치 유지: ffmpeg atempo). 결과는 source 옆 임시 WAV"""
    if abs(factor - 1.0) < 1e-3:
        return read_wav(source)
    source = Path(source)
    tmp = source.with_name(f"{source.stem}_x{factor:.2f}.wav")
    subprocess.run(
        [ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(source),
         "-filter:a", f"atempo={factor}", "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", str(tmp)],
        check=True,
    )
    return read_wav(tmp)


def seconds(samples: np.ndarray) -> float:
    return samples.size / RATE
