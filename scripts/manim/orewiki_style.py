"""
ORE Wiki 개념 브리핑 영상 공용 스타일 (Manim)

모든 개념 영상이 같은 HUD · 팔레트 · 폰트 · 안전 영역을 쓰도록 묶은 모듈.

- 팔레트 / 폰트 / 안전 영역 상수
- HUD: 좌상단 배지, 우상단 챕터 표시, 하단 4단계 진행 바 (전 챕터 상시 유지)
- 공용 위젯: txt(), fit(), rrect(), pill()
- AudioFirstScene: 오디오 타임라인 JSON 의 절대 시각에 맞춰 재생하는 씬 베이스.
  run_time 을 직접 쓰지 않고 go(절대 시각) 로 재생하므로 타이밍이 오디오 길이에서만 결정된다.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from manim import *

# ── 팔레트 ────────────────────────────────────────────────────────────────
BG = "#0B1220"  # Deep Navy Slate
CARD = "#111C30"
CARD_2 = "#16233B"
BADGE_FILL = "#0F1D32"
PANEL_FILL = "#0D1728"
PRIMARY = "#38BDF8"  # Sky Blue — 활성/핵심
PRIMARY_2 = "#60A5FA"  # Blue
SECONDARY = "#2DD4BF"  # Teal — 초기 단계/보조
HIGHLIGHT = "#F59E0B"  # Amber — 데이터 포인트/수치
CONTRAST = "#FB7185"  # Coral — 한계/경고
XML = "#818CF8"  # Indigo — 설정/XML
TEXT = "#F8FAFC"  # 본문
TEXT_SOFT = "#CBD5E1"  # 챕터 제목
MUTED = "#94A3B8"  # 보조 텍스트/축
STEP_OFF = "#64748B"  # 비활성 스텝
DIM = "#475569"  # 비활성
RULE = "#233047"  # 헤더 구분선

FONT = "Noto Sans KR"

# ── 레이아웃 ──────────────────────────────────────────────────────────────
SAFE_X = (-6.1, 6.1)  # 본문 그래픽 안전 영역
SAFE_Y = (-2.7, 2.5)
HEADER_Y = 3.45
RULE_Y = 3.1
STEPPER_Y = -3.55
EDGE_X = 6.85  # 배지/챕터 표시/구분선의 좌우 끝


def txt(s, size=22, color=TEXT, weight=NORMAL, **kwargs):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight, **kwargs)


def fit(m, max_width):
    """박스 너비를 넘지 않도록 폭 맞춤"""
    if m.width > max_width:
        m.scale_to_fit_width(max_width)
    return m


def rrect(width, height, stroke=PRIMARY, stroke_width=1.8, fill=CARD, fill_opacity=0.9, radius=0.14):
    return RoundedRectangle(
        corner_radius=radius,
        width=width,
        height=height,
        stroke_color=stroke,
        stroke_width=stroke_width,
        fill_color=fill,
        fill_opacity=fill_opacity,
    )


def pill(inner, color, pad_x=0.28, pad_y=0.1, fill_opacity=0.12, stroke_width=1.5, fill=None):
    """반투명 라운드 필(콜아웃 Pill) 안에 텍스트/묶음을 넣는다"""
    box = RoundedRectangle(
        corner_radius=inner.height / 2 + pad_y,
        width=inner.width + 2 * pad_x,
        height=inner.height + 2 * pad_y,
        stroke_color=color,
        stroke_width=stroke_width,
        fill_color=fill or color,
        fill_opacity=fill_opacity,
    )
    return VGroup(box, inner)


def overlay_pill(text, size, color, weight=NORMAL, pad_x=0.28, pad_y=0.09):
    """그래픽 위에 얹어도 읽히도록 어두운 바탕을 가진 콜아웃 필"""
    return pill(txt(text, size, color, weight), color, pad_x=pad_x, pad_y=pad_y, fill=BADGE_FILL, fill_opacity=0.92)


class HUD:
    """고정 HUD 크롬: 배지 + 헤더 구분선 + 우상단 챕터 표시 + 하단 4단계 진행 바

    모든 조각은 씬에 foreground 로 한 번만 올라가고, 챕터 전환은 opacity 애니메이션으로만 한다.
    """

    def __init__(self, steps, chapters):
        assert len(steps) == 4 and len(chapters) == 4
        self.badge = pill(
            txt("ORE WIKI · CONCEPT BRIEFING", 17, PRIMARY_2),
            PRIMARY, pad_x=0.2, pad_y=0.1, fill=BADGE_FILL, fill_opacity=0.85,
        )
        self.badge.move_to([-EDGE_X, HEADER_Y, 0], aligned_edge=LEFT)
        self.rule = Line([-EDGE_X, RULE_Y, 0], [EDGE_X, RULE_Y, 0], stroke_width=1.2, color=RULE)

        self.chapter_labels = []
        for i, title in enumerate(chapters, start=1):
            label = VGroup(
                txt(f"{i:02d}", 22, TEXT_SOFT, BOLD),
                txt(title, 22, TEXT_SOFT),
            ).arrange(RIGHT, buff=0.14)
            label.move_to([EDGE_X, HEADER_Y, 0], aligned_edge=RIGHT)
            self.chapter_labels.append(label)

        bold = [txt(f"{i:02d} {label}", 22, PRIMARY, BOLD) for i, label in enumerate(steps, start=1)]
        row = VGroup(*bold).arrange(RIGHT, buff=1.15).move_to([0, STEPPER_Y, 0])
        self.step_on, self.step_off = [], []
        for i, label in enumerate(steps, start=1):
            on = bold[i - 1]
            off = txt(f"{i:02d} {label}", 22, STEP_OFF).move_to(on)
            self.step_on.append(on)
            self.step_off.append(off)

        self.current = 1
        for i in range(4):
            self.chapter_labels[i].set_opacity(1 if i == 0 else 0)
            self.step_on[i].set_opacity(1 if i == 0 else 0)
            self.step_off[i].set_opacity(0 if i == 0 else 1)

    def pieces(self):
        """씬에 foreground 로 올릴 조각 전체"""
        return [self.badge, self.rule, *self.chapter_labels, *self.step_on, *self.step_off]

    def switch(self, n):
        """챕터 표시와 진행 바를 n 챕터로 바꾸는 애니메이션 목록 (호출자가 go() 로 재생)"""
        cur = self.current
        self.current = n
        return [
            self.chapter_labels[cur - 1].animate.set_opacity(0),
            self.chapter_labels[n - 1].animate.set_opacity(1),
            self.step_on[cur - 1].animate.set_opacity(0),
            self.step_off[cur - 1].animate.set_opacity(1),
            self.step_off[n - 1].animate.set_opacity(0),
            self.step_on[n - 1].animate.set_opacity(1),
        ]


class AudioFirstScene(Scene):
    """오디오 타임라인 JSON 의 절대 시각에 맞춰 재생하는 씬 베이스

    타임라인 형식 (build_*.py 가 생성):
      {"duration": 83.13, "beats": {"s1": {"start": 0.8, "end": 5.87, ...}, ...}}
    씬 안에서 run_time 을 직접 지정하지 않는다. go(시각) 는 "그 시각까지" 재생한다.
    """

    timeline_path = None  # 하위 씬에서 지정

    def setup(self):
        self.timeline = json.loads(Path(self.timeline_path).read_text(encoding="utf-8"))
        if self.timeline.get("estimated"):
            print("\n" + "!" * 78)
            print("!! 타임라인이 추정치입니다 (TTS 미적용). 이 렌더는 레이아웃 검수용 드래프트입니다.")
            print("!" * 78 + "\n")
        self.frame_no = 0
        self.stage = []  # HUD 를 제외한 현재 화면의 본문 묶음
        # 애니메이션 캐시를 끈다: 캐시된 구간은 실제로 그리지 않아 renderer.time 이 멈춰 프레임 대조가 깨지고,
        # 예전 실행의 프레임 수가 그대로 이어질 수 있다. 오디오 동기화를 위해선 매번 실제로 그려야 한다.
        config.disable_caching = True
        # 보이지 않는 점: hold() 를 정지 프레임 복사가 아니라 보통 play() 로 흘러가게 한다 (프레임 수 계산이 같아지도록)
        self.spacer = Dot(radius=0.01, color=BG, fill_opacity=0, stroke_opacity=0)

    # ── 시각 조회 ──
    @property
    def fps(self):
        return config.frame_rate

    @property
    def t(self):
        return self.frame_no / self.fps

    def at(self, beat):
        return self.timeline["beats"][beat]["start"]

    def end(self, beat):
        return self.timeline["beats"][beat]["end"]

    def frac(self, beat, f):
        """문장 재생 구간 안의 상대 시각 (f=0 시작, f=1 끝)"""
        return self.at(beat) + f * (self.end(beat) - self.at(beat))

    @property
    def total(self):
        return self.timeline["duration"]

    # ── 재생 ──
    def _frames_to(self, t):
        n = int(round(t * self.fps)) - self.frame_no
        if n < 2:
            raise ValueError(f"시각 {t:.3f}s 은 현재 {self.t:.3f}s 에서 2프레임 이상 뒤여야 합니다 (재생 순서 오류)")
        return n

    def go(self, t, *anims, **kwargs):
        """애니메이션을 정확히 절대 시각 t 까지 재생한다 (디폴트로 n 프레임)"""
        n = self._frames_to(t)
        # Manim 은 np.arange(0, run_time, 1/fps) 로 프레임을 세므로 정확히 n/fps 를 주면 부동소수점 오차로
        # n+1 프레임이 그려질 수 있다. 반 프레임 모자란 값을 줘야 항상 n 프레임이 된다.
        self.play(*anims, run_time=(n - 0.5) / self.fps, **kwargs)
        self._advance(n)

    def hold(self, t):
        """절대 시각 t 까지 정지 화면 유지"""
        try:
            n = self._frames_to(t)
        except ValueError:
            return
        self.play(self.spacer.animate.set_opacity(0), run_time=(n - 0.5) / self.fps)
        self._advance(n)

    def _advance(self, n):
        """타임라인 프레임 수를 갱신하고 실제로 그려진 프레임 수와 맞는지 확인한다"""
        self.frame_no += n
        drawn = round(self.renderer.time * self.fps)
        if drawn != self.frame_no:
            raise RuntimeError(f"프레임 수 불일치: 타임라인 {self.frame_no}프레임, 실제 렌더 {drawn}프레임")

    # ── 본문 관리 ──
    def track(self, *mobjects):
        """본문 묶음을 stage 에 등록한다 (챕터 정리 시 함께 지워진다)"""
        self.stage += list(mobjects)

    def untrack(self, *mobjects):
        self.stage = [m for m in self.stage if m not in mobjects]

    def appear(self, t, *mobjects, shift=UP * 0.12, **kwargs):
        """FadeIn 으로 t 까지 등장시키고 stage 에 등록한다"""
        self.go(t, *[FadeIn(m, shift=shift, **kwargs) for m in mobjects])
        self.track(*mobjects)

    def vanish(self, t, *mobjects, **kwargs):
        """FadeOut 으로 t 까지 퇴장시키고 stage 에서 뺀다"""
        self.go(t, *[FadeOut(m, **kwargs) for m in mobjects])
        self.untrack(*mobjects)

    def clear_stage(self, t):
        """현재 본문을 모두 t 까지 페이드아웃한다 (챕터 전환용)"""
        if self.stage:
            self.go(t, *[FadeOut(m) for m in list(self.stage)])
        self.stage = []

    def check_safe(self, label=""):
        """안전 영역(HUD 크롬 침범)을 벗어난 본문 묶음이 있으면 출력 (챕터 전환 시 자동 실행)"""
        bad = self.outside_safe()
        if bad:
            print(f"\n[QA] 안전 영역 침범 {label}:")
            for b in bad:
                print("   ", b)
        return bad

    def outside_safe(self, eps=0.03):
        """안전 영역을 벗어난 본문 묶음을 설명 문자열로 반환"""
        out = []
        for m in self.stage:
            if not m.width:
                continue
            if m.get_left()[0] < SAFE_X[0] - eps or m.get_right()[0] > SAFE_X[1] + eps \
                    or m.get_bottom()[1] < SAFE_Y[0] - eps or m.get_top()[1] > SAFE_Y[1] + eps:
                out.append(
                    f"{_describe(m)} x[{m.get_left()[0]:.2f},{m.get_right()[0]:.2f}] "
                    f"y[{m.get_bottom()[1]:.2f},{m.get_top()[1]:.2f}]"
                )
        return out


def _describe(m):
    label = getattr(m, "text", None)
    if label:
        return f"Text('{label[:18]}')"
    if isinstance(m, VGroup) and len(m):
        inner = getattr(m[0], "text", None) or getattr(m[-1], "text", None)
        if inner:
            return f"Group('{inner[:18]}')"
    return type(m).__name__


class Map:
    """데이터 좌표 → 화면 좌표 선형 변환"""

    def __init__(self, origin, sx, sy):
        self.origin = np.array([origin[0], origin[1], 0.0])
        self.sx, self.sy = sx, sy

    def __call__(self, x, y):
        return self.origin + np.array([x * self.sx, y * self.sy, 0.0])
