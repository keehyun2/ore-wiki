---
title: 운영 로그
---

# Operations Log

## [2026-05-18 17:37:45] ingest | userguide.pdf

## [2026-05-18 18:18:10] query | sources 에 userguide.json 에서 162~177 페이지의 yeild curve 관련해서 정리해주세요  

## [2026-05-18 18:24:40] query | sources 에 userguide.json 에서 162~177 페이지의 yeild curve 관련해서 정리해주세요

## [2026-05-20 07:35:52] query | fixing history 에 VNIBOR 은 allow values 에 없어서 에러나는데 따로직접등록하는 방법이 있나요?  


## [2026-12-15 11:11:47] video | Manim으로 concepts/monte-carlo-simulation 인트로 영상 생성 — scripts/manim/monte_carlo_intro.py → content/ko/assets/monte-carlo-simulation-intro.mp4 (1분 24초, 1080p30) + 자막 scripts/captions/monte-carlo-simulation-intro.ko.srt + 페이지 영상 섹션 추가

## [2026-12-15 12:34:49] video | 같은 영상을 Remotion으로 재구성 — scripts/remotion/ (Remotion 4.0.550, 독립 패키지) → scripts/remotion/out/monte-carlo-simulation-intro.mp4 (1분 24초, 1080p30). 장면 타이밍·자막은 Manim 버전과 동일. 아직 content/ko/assets의 Manim 영상은 교체하지 않음

## [2026-12-16 10:32:31] video | 몬테카를로 인트로 영상을 Audio-First 파이프라인(Gemini TTS + Manim)으로 재제작 — scripts/manim/build_monte_carlo.py tts(문장별 Gemini TTS gemini-3.8-flash-tts, Charon) → monte_carlo_intro.py 렌더 → build_monte_carlo.py mux → content/ko/assets/monte-carlo-simulation-intro.mp4 (1분 23초, 1080p30, H.264/AAC/faststart). 4챕터(도입/작동 원리/비교·성능/ORE 구조) + 고정 HUD, 모든 재생 시각은 측정 오디오 타임라인 기준. 자막 scripts/captions/monte-carlo-simulation-intro.ko.srt 13개 큐 재생성, 페이지 영상 길이 표기 갱신

## [2026-12-16 17:10:00] video | 몬테카를로 인트로 영상 나레이션을 Orus 단일 보이스로 재생성 및 호흡 여유 확보 (TEMPO 1.0, GAP 0.85s, CHAPTER_GAP 1.5s) → content/ko/assets/monte-carlo-simulation-intro.mp4 (1분 36초, 1080p30), 자막 및 페이지 길이 표기 갱신 후 배포
