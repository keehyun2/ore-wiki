"""
몬테카를로 시뮬레이션 인트로 영상 (ORE Wiki 개념 브리핑, Manim + Gemini TTS)

Audio-First 파이프라인. 이 파일의 재생 시각은 전부 build_monte_carlo.py 가 실제 TTS 오디오
길이로 만든 타임라인 JSON(media/timing/)에서 온다. run_time 숫자를 직접 쓰지 않는다.

빌드 (scripts/manim 에서 실행):
  python build_monte_carlo.py tts
  python -m manim render --resolution 1920,1080 --fps 30 --media_dir media monte_carlo_intro.py MonteCarloIntro
  python build_monte_carlo.py mux        # → content/ko/assets/monte-carlo-simulation-intro.mp4

렌더 결과(무성): media/videos/monte_carlo_intro/1080p30/MonteCarloIntro.mp4
자막: scripts/captions/monte-carlo-simulation-intro.ko.srt (build_monte_carlo.py tts 가 생성)
"""

import sys
from pathlib import Path

import numpy as np
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parent))

import orewiki_style as S
from orewiki_style import (AudioFirstScene, HUD, Map, BADGE_FILL, CARD, CONTRAST, DIM, HIGHLIGHT, MUTED,
                           PANEL_FILL, PRIMARY, PRIMARY_2, RULE, SECONDARY, TEXT, TEXT_SOFT, XML,
                           fit, overlay_pill, pill, rrect, txt)

config.background_color = S.BG

HERE = Path(__file__).resolve().parent
TIMELINE = HERE / "media" / "timing" / "monte-carlo-simulation-intro.json"

STEPS = ["도입", "작동 원리", "비교 · 성능", "ORE 구조"]
TITLES = [
    "몬테카를로 시뮬레이션 (Monte Carlo)",
    "작동 원리 (경로 → 시장 → NPV 큐브)",
    "단일 시나리오 vs 몬테카를로",
    "ORE 시뮬레이션 파이프라인",
]


# ── 그리기 도우미 ─────────────────────────────────────────────────────────
def random_walks(n, steps, seed, spread):
    """t ∈ [0, 1] 구간의 랜덤 워크 (시작값 0). 최대 절댓값이 spread 가 되도록 정규화한 (n, steps+1) 배열"""
    rng = np.random.default_rng(seed)
    inc = rng.normal(0.0, 1.0 / np.sqrt(steps), (n, steps))
    path = np.hstack([np.zeros((n, 1)), np.cumsum(inc, axis=1)])
    return path * (spread / np.max(np.abs(path)))


def line(mapping, xs, ys, color, width=2.4, opacity=1.0):
    """데이터 좌표 (xs, ys) 를 부드러운 선으로"""
    pts = np.array([mapping(x, y) for x, y in zip(xs, ys)])
    vm = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity, fill_opacity=0)
    vm.set_points_smoothly(pts)
    return vm


def dashed(vm, n=24):
    return DashedVMobject(vm, num_dashes=n)


def mix(c1, c2, alpha):
    """두 팔레트 색을 섞는다"""
    return ManimColor(c1).interpolate(ManimColor(c2), alpha)


def axes(mapping, x_max, y_min, y_max, color=MUTED, width=2.0):
    """왼쪽 아래를 원점으로 하는 L자 축 (화살표 포함)"""
    return VGroup(
        Arrow(mapping(0, y_min), mapping(x_max, y_min), buff=0, stroke_width=width, color=color,
              tip_length=0.16, max_tip_length_to_length_ratio=0.2),
        Arrow(mapping(0, y_min), mapping(0, y_max), buff=0, stroke_width=width, color=color,
              tip_length=0.16, max_tip_length_to_length_ratio=0.2),
    )


def lagged(mobjects, anim, ratio=0.012, **kwargs):
    """여러 묶음이 거의 동시에 시작해 차례로 시작되는 LaggedStart"""
    return LaggedStart(*[anim(m, **kwargs) for m in mobjects], lag_ratio=ratio)


def arrow(x0, x1, y, color=MUTED):
    return Arrow([x0, y, 0], [x1, y, 0], buff=0, stroke_width=2.5, color=color, tip_length=0.15)


class MonteCarloIntro(AudioFirstScene):
    timeline_path = str(TIMELINE)

    def setup(self):
        super().setup()
        self.hud = HUD(STEPS, TITLES)
        self.add_foreground_mobjects(*self.hud.pieces())

    def construct(self):
        self.chapter1()
        self.chapter2()
        self.chapter3()
        self.chapter4()
        self.hold(self.total)

    def transition(self, prev_last, next_chapter, build=lambda: None):
        """챕터 전환: 이전 본문 페이드아웃 → HUD 교체 → 다음 챕터 기본 구조 등장 (챕터 사이 여백 안에서 처리)"""
        end = self.end(prev_last)
        self.check_safe(f"챕터 {next_chapter - 1} 종료 시점")
        self.hold(end)  # 마지막 문장이 끝날 때까지 화면을 그대로 유지한다
        self.clear_stage(end + 0.3)
        self.go(end + 0.5, *self.hud.switch(next_chapter))
        build()

    # ══ 01 도입 — 왜 필요한가 ══════════════════════════════════════════════
    def chapter1(self):
        # 타이틀 + 한 줄 직관 정의
        head = VGroup(
            txt("몬테카를로 시뮬레이션", 66, TEXT, BOLD),
            txt("(Monte Carlo Simulation)", 32, PRIMARY),
        ).arrange(DOWN, buff=0.14)
        defn = overlay_pill("우연을 이용해 수천 개의 미래를 그려 내는 리스크 분석 엔진", 24, PRIMARY,
                            pad_x=0.4, pad_y=0.12)
        VGroup(head, defn).arrange(DOWN, buff=0.55).move_to([0, 0.15, 0])
        self.appear(0.9, head, shift=UP * 0.2)
        self.appear(self.frac("s1", 0.5), defn)
        self.hold(self.end("s1"))
        self.vanish(self.at("s2") - 0.05, head, defn)

        # 문제 상황: 오늘의 시장은 알지만 미래는 비어 있다
        m = Map((-4.5, -0.05), 2.02, 0.52)  # x: 0~5년, y: 시장 위험 요소 -3~+3
        ax = axes(m, 5.05, -3.25, 3.3)
        self.go(self.at("s2") + 0.6, Create(ax))
        self.track(ax)

        ticks = VGroup()
        for yr in range(1, 6):
            x = m(yr, 0)[0]
            ticks.add(Line([x, -1.78, 0], [x, -1.68, 0], stroke_width=1.5, color=MUTED))
            ticks.add(txt(f"{yr}Y", 18, MUTED).move_to([x, -1.98, 0]))
        ticks.add(txt("지금", 18, SECONDARY, BOLD).move_to([m(0, 0)[0], -1.98, 0]))
        ticks.add(txt("시간 (Time)", 19, MUTED).move_to([0.6, -2.42, 0]))
        ticks.add(txt("시장 위험 요소 (금리 · 환율 · 주식)", 19, MUTED)
                  .move_to([m(0, 0)[0] + 0.25, 1.9, 0], aligned_edge=LEFT))
        self.appear(self.at("s2") + 0.85, ticks, shift=None)

        today = VGroup(
            Dot(m(0, 0), radius=0.085, color=SECONDARY),
            txt("오늘 시장", 19, SECONDARY, BOLD).move_to([m(0, 0)[0] - 0.15, 0.12, 0], aligned_edge=RIGHT),
        )
        self.appear(self.frac("s2", 0.38), today, shift=DOWN * 0.1)

        # 미래는 알 수 없다: ? 마커 + 경고성 콜아웃
        marks = VGroup(*[txt("?", 40, CONTRAST, BOLD).move_to(m(x, y)) for x, y in
                         [(1.2, 1.75), (1.9, -1.9), (3.4, 1.8), (4.3, -1.8), (4.5, 1.3), (2.3, -1.6)]])
        self.go(self.frac("s2", 0.72), lagged(marks, FadeIn, ratio=0.22, scale=0.5))
        self.track(marks)
        warn = overlay_pill("미래 시장은 정해져 있지 않다", 22, CONTRAST).move_to(m(2.75, 0.05))
        self.appear(self.frac("s2", 0.93), warn)
        self.hold(self.end("s2"))
        self.vanish(self.at("s3") - 0.02, marks, warn)

        # 결과물: 수천 개의 미래 경로가 한꺼번에 그려진다
        xs = np.linspace(0, 5, 45)
        walks = random_walks(34, 44, seed=7, spread=2.75)
        lo, hi = np.percentile(walks, 12, axis=0), np.percentile(walks, 88, axis=0)
        band = Polygon(*[m(x, y) for x, y in zip(xs, hi)], *[m(x, y) for x, y in zip(xs[::-1], lo[::-1])],
                       stroke_width=0, fill_color=PRIMARY, fill_opacity=0.0)
        self.add(band)  # 경로보다 먼저 올라 뒤쪽에 깔리게 한다 (s3b 에서 채운다)
        self.track(band)

        paths, ends = VGroup(), VGroup()
        for i, row in enumerate(walks):
            color = SECONDARY if i % 7 == 0 else PRIMARY
            opacity = 0.3 + 0.5 * ((i * 5) % 8) / 7
            paths.add(line(m, xs, row, color, width=2.3, opacity=opacity))
            ends.add(Dot(m(5, row[-1]), radius=0.045, color=color, fill_opacity=min(opacity + 0.3, 1.0)))
        counter = ValueTracker(0)
        count_lbl = always_redraw(
            lambda: txt(f"경로 {int(counter.get_value()):,}", 24, HIGHLIGHT, BOLD).move_to([4.55, 1.92, 0])
        )
        self.add(count_lbl)
        self.track(count_lbl)
        self.go(self.frac("s3", 0.82), lagged(paths, Create), counter.animate.set_value(1000))
        self.track(paths)
        self.appear(self.frac("s3", 0.9), ends, shift=None, scale=0.4)

        pill3 = overlay_pill("수천 개의 미래 경로", 22, PRIMARY).move_to(m(2.75, 0.05))
        self.appear(self.frac("s3", 0.96), pill3)
        self.go(self.frac("s3b", 0.25), band.animate.set_fill(opacity=0.16))
        self.hold(self.frac("s3b", 0.32))
        self.vanish(self.frac("s3b", 0.4), pill3)
        self.appear(self.frac("s3b", 0.72),
                    overlay_pill("수천 개 경로 → 리스크의 전체 그림", 22, PRIMARY).move_to(m(2.75, 0.05)))

    # ══ 02 핵심 작동 원리 — 단계별 메커니즘 ══════════════════════════════════
    def step_card(self, num, title, sub, color, x):
        c = np.array([x, 1.99, 0.0])
        box = rrect(3.5, 0.92, stroke=DIM, stroke_width=1.4, fill=CARD, fill_opacity=0.9).move_to(c)
        bar = RoundedRectangle(corner_radius=0.035, width=2.6, height=0.07, stroke_width=0,
                               fill_color=color, fill_opacity=0.3).move_to(box.get_top())
        num_bg = Circle(radius=0.15, stroke_color=color, stroke_width=1.5, fill_color=color, fill_opacity=0.2)
        num_t = txt(str(num), 17, color, BOLD).move_to(num_bg)
        title_row = VGroup(VGroup(num_bg, num_t), fit(txt(title, 21, MUTED, BOLD), 2.5)).arrange(RIGHT, buff=0.14)
        title_row.move_to(c + UP * 0.19)
        sub_t = fit(txt(sub, 15, DIM), 3.1).move_to(c + DOWN * 0.22)
        return VGroup(box, bar, title_row, sub_t)

    def card_anim(self, card, state, color):
        """active: 지금 설명 중인 카드(테두리·상단 강조선 밝게), done: 설명이 끝난 카드(흐리게 유지)"""
        box, bar, (badge, title), sub_t = card
        num_bg, num_t = badge
        if state == "active":
            return [
                box.animate.set_stroke(color=color, width=2.5, opacity=1),
                bar.animate.set_fill(color=color, opacity=1).stretch_to_fit_width(3.1),
                num_bg.animate.set_fill(color=color, opacity=1),
                num_t.animate.set_color(S.BG),
                title.animate.set_color(color),
                sub_t.animate.set_color(TEXT_SOFT),
            ]
        return [
            box.animate.set_stroke(color=color, width=1.6, opacity=0.55),
            bar.animate.set_fill(color=color, opacity=0.6),
            num_bg.animate.set_fill(color=color, opacity=0.25),
            num_t.animate.set_color(color),
            sub_t.animate.set_color(MUTED),
        ]

    def panel_anim(self, panel, color):
        """패널 테두리: color 가 None 이면 비활성 상태로 되돌린다"""
        if color is None:
            return panel.animate.set_stroke(color=RULE, width=1.2, opacity=1)
        return panel.animate.set_stroke(color=color, width=1.8, opacity=1)

    def tag(self, text, color, x):
        """패널 상단의 설정 블록 태그"""
        return pill(txt(text, 14, color), color, pad_x=0.2, pad_y=0.07, fill=color, fill_opacity=0.12) \
            .move_to([x, 0.93, 0])

    def chapter2(self):
        colors = [SECONDARY, PRIMARY, HIGHLIGHT]
        xs = [-4.35, 0.0, 4.35]
        cards = VGroup(*[
            self.step_card(1, "경로 생성", "난수로 미래 경로를 대량 생성", colors[0], xs[0]),
            self.step_card(2, "시나리오 시장", "시점별 곡선 · 변동성 표면", colors[1], xs[1]),
            self.step_card(3, "NPV 큐브", "경로 × 시간 × 거래", colors[2], xs[2]),
        ])
        panels = VGroup(*[
            rrect(3.5, 3.02, stroke=RULE, stroke_width=1.2, fill=PANEL_FILL, fill_opacity=0.7).move_to([x, -0.29, 0])
            for x in xs
        ])
        tags = [self.tag("Parameters · Samples · Seed", XML, xs[0]),
                self.tag("CrossAssetModel · Market", XML, xs[1]),
                self.tag("엔진 산출물", HIGHLIGHT, xs[2])]
        captions = [
            overlay_pill("난수로 금리 · 환율 · 주식의 미래 경로를 대량 생성", 19, colors[0]).move_to([0, -2.3, 0]),
            overlay_pill("경로 × 시점마다 곡선과 변동성 표면을 만들어 시장으로", 19, colors[1]).move_to([0, -2.3, 0]),
            overlay_pill("모든 거래의 미래 가치(NPV)를 큐브에 쌓는다", 19, colors[2]).move_to([0, -2.3, 0]),
        ]
        arrows = [arrow(-2.52, -1.88, -0.29), arrow(1.88, 2.52, -0.29)]

        # 단계 1 — 무작위 경로
        pm = Map((-5.72, -0.35), 2.62, 0.62)
        mini_ax = VGroup(
            Line([-5.82, -1.08, 0], [-2.95, -1.08, 0], stroke_width=1.6, color=MUTED),
            Line([-5.82, -1.08, 0], [-5.82, 0.5, 0], stroke_width=1.6, color=MUTED),
        )
        p1 = VGroup(*[line(pm, np.linspace(0, 1, 31), row, PRIMARY, width=2.2, opacity=0.35 + 0.5 * (k % 3) / 2)
                      for k, row in enumerate(random_walks(12, 30, seed=11, spread=0.98))])

        # 단계 2 — 시점별 곡선과 변동성 표면
        t_axis = Arrow([-1.6, 0.05, 0], [0.2, 0.05, 0], buff=0, stroke_width=1.6, color=MUTED, tip_length=0.12)
        dots2 = VGroup(*[Dot([x, 0.05, 0], radius=0.06, color=PRIMARY) for x in (-1.45, -1.0, -0.55)])
        u = np.linspace(0, 1, 24)
        curves = VGroup(*[
            VMobject(stroke_color=PRIMARY, stroke_width=2.6, fill_opacity=0).set_points_smoothly(
                [np.array([x + 0.36 * s, 0.05 + h * 0.6 * (1 - np.exp(-3.2 * s)) / (1 - np.exp(-3.2)), 0]) for s in u])
            for x, h in zip((-1.45, -1.0, -0.55), (0.8, 1.0, 1.1))
        ])
        grid = VGroup(*[
            Square(side_length=0.17, stroke_width=0.8, stroke_color=S.BG,
                   fill_color=mix(PRIMARY, HIGHLIGHT, min(1.0, 0.15 + 0.16 * j + 0.1 * abs(i - 1.5))),
                   fill_opacity=0.85).move_to([-1.46 + j * 0.18, -0.97 + i * 0.18, 0])
            for i in range(4) for j in range(4)
        ])
        lbl2 = VGroup(txt("수익률 곡선", 18, PRIMARY).move_to([1.05, 0.35, 0]),
                      txt("변동성 표면", 18, HIGHLIGHT).move_to([0.93, -0.69, 0]))

        # 단계 3 — NPV 큐브 (경로 × 시간 × 거래)
        cc = np.array([4.15, -0.5, 0.0])
        cube = VGroup(*[
            Dot(cc + np.array([(i - 2) * 0.27 + (k - 2) * 0.1, (j - 2) * 0.25 + (k - 2) * 0.09, 0.0]),
                radius=0.036, color=mix(PRIMARY, XML, k / 4), fill_opacity=0.9)
            for i, j, k in np.ndindex(5, 5, 5)
        ])
        cube_lbl = [txt("경로", 16, MUTED).move_to([5.3, -1.14, 0]),
                    txt("시간", 16, MUTED).move_to([3.2, 0.42, 0]),
                    txt("거래", 16, MUTED).move_to([5.1, 0.42, 0])]

        self.transition("s3b", 2, lambda: self.appear(self.at("s4") - 0.03, cards, panels))

        # s4 — 경로 생성
        self.go(self.at("s4") + 0.45, *self.card_anim(cards[0], "active", colors[0]),
                self.panel_anim(panels[0], colors[0]))
        self.appear(self.at("s4") + 0.75, captions[0], shift=UP * 0.1)
        self.go(self.at("s4") + 1.1, Create(mini_ax))
        self.track(mini_ax)
        self.appear(self.frac("s4", 0.25), tags[0], shift=DOWN * 0.1)
        self.go(self.frac("s4", 0.82), lagged(p1, Create))
        self.track(p1)

        # s5 — 시나리오 시장
        self.go(self.at("s5") - 0.2, GrowArrow(arrows[0]))
        self.track(arrows[0])
        self.go(self.at("s5") + 0.25, *self.card_anim(cards[0], "done", colors[0]),
                *self.card_anim(cards[1], "active", colors[1]),
                self.panel_anim(panels[0], None), self.panel_anim(panels[1], colors[1]))
        self.vanish(self.at("s5") + 0.4, captions[0])
        self.appear(self.at("s5") + 0.6, captions[1], shift=UP * 0.1)
        self.appear(self.at("s5") + 0.85, tags[1], shift=DOWN * 0.1)
        self.go(self.at("s5") + 1.15, Create(t_axis))
        self.track(t_axis)
        self.appear(self.at("s5") + 1.4, dots2, shift=None, scale=0.4)
        self.go(self.frac("s5", 0.55), lagged(curves, Create, ratio=0.3))
        self.track(curves)
        self.go(self.frac("s5", 0.8), lagged(grid, FadeIn, ratio=0.08, scale=0.5))
        self.track(grid)
        self.appear(self.frac("s5", 0.88), lbl2, shift=None)
        self.go(self.frac("s5", 0.98), *self.card_anim(cards[1], "done", colors[1]))

        # s6 — NPV 큐브
        self.go(self.at("s6") - 0.2, GrowArrow(arrows[1]))
        self.track(arrows[1])
        self.go(self.at("s6") + 0.25, *self.card_anim(cards[2], "active", colors[2]),
                self.panel_anim(panels[1], None), self.panel_anim(panels[2], colors[2]))
        self.vanish(self.at("s6") + 0.45, captions[1])
        self.appear(self.at("s6") + 0.65, captions[2], shift=UP * 0.1)
        self.appear(self.at("s6") + 0.85, tags[2], shift=DOWN * 0.1)
        self.go(self.frac("s6", 0.52), lagged(cube, FadeIn, ratio=0.01, shift=DOWN * 0.2, scale=0.3))
        self.track(cube)
        for lbl, f in zip(cube_lbl, (0.52, 0.62, 0.72)):
            self.appear(self.frac("s6", f) + 0.22, lbl, shift=None)
        self.go(self.frac("s6", 0.93), Indicate(cube, color=HIGHLIGHT, scale_factor=1.07))

    # ══ 03 비교 · 성능 — 단일 시나리오 vs 몬테카를로 ════════════════════════
    def chapter3(self):
        # x 0~1: 지금→1Y (경로), x 1.08~1.9: 1Y 시점 결과 분포
        L = Map((-5.72, 0.15), 2.2, 0.5)
        R = Map((0.13, 0.15), 2.2, 0.5)
        badges = VGroup(
            overlay_pill("단일 시나리오 1개 (한계)", 20, CONTRAST, BOLD).move_to([-3.7, 2.25, 0]),
            overlay_pill("몬테카를로 1,000경로 (강점)", 20, PRIMARY, BOLD).move_to([2.15, 2.25, 0]),
        )
        frame = VGroup(axes(L, 2.02, -2.35, 2.75), axes(R, 2.02, -2.35, 2.75))
        for mapping in (L, R):
            frame.add(txt("지금", 18, SECONDARY, BOLD).move_to([mapping(0, 0)[0], -1.22, 0]))
            frame.add(txt("1Y", 18, MUTED).move_to([mapping(1.0, 0)[0], -1.22, 0]))
            frame.add(txt("1Y 시점 결과", 16, MUTED).move_to([mapping(1.5, 0)[0], 1.42, 0]))
        frame.add(txt("포트폴리오 가치 (NPV)", 19, MUTED)
                  .move_to([L(0, 0)[0] + 0.25, 1.76, 0], aligned_edge=LEFT))
        self.transition("s6", 3, lambda: self.appear(self.at("s7") - 0.03, badges, frame))

        # s7 — 시나리오가 하나면 결과도 하나, 그 바깥(극단 손실)은 보이지 않는다
        x1 = np.linspace(0, 1, 30)
        one = dashed(line(L, x1, 0.95 * x1 + 0.08 * np.sin(9 * x1), CONTRAST, width=3.3), 26)
        one_dot = Dot(L(1, 0.95), radius=0.08, color=CONTRAST)
        one_bar = Rectangle(width=L.sx * 0.34, height=0.12, stroke_width=0, fill_color=CONTRAST, fill_opacity=0.85)
        one_bar.move_to(L(1.08, 0.95), aligned_edge=LEFT)
        one_lbl = overlay_pill("결과 1개", 18, CONTRAST).move_to([-1.7, 0.78, 0])
        ghost = VGroup(
            dashed(line(L, x1, 2.05 * x1 + 0.1 * np.sin(7 * x1), CONTRAST, width=2.0, opacity=0.55), 22),
            dashed(line(L, x1, -(2.05 * x1 + 0.1 * np.sin(7 * x1)), CONTRAST, width=2.0, opacity=0.5), 22),
        )
        ghost_q = VGroup(*[txt("?", 34, CONTRAST, BOLD).move_to(L(0.55, v)) for v in (2.1, -2.1)])
        warn = overlay_pill("극단 손실: 안 보임", 17, CONTRAST).move_to([-1.7, -0.5, 0])

        self.go(self.frac("s7", 0.3), Create(one))
        self.track(one)
        self.go(self.frac("s7", 0.42), FadeIn(one_dot, scale=0.3), FadeIn(one_bar, scale=0.3))
        self.track(one_dot, one_bar)
        self.appear(self.frac("s7", 0.5), one_lbl)
        self.go(self.frac("s7", 0.8), lagged(ghost, Create, ratio=0.4), lagged(ghost_q, FadeIn, ratio=0.5, scale=0.5))
        self.track(ghost, ghost_q)
        self.appear(self.frac("s7", 0.97), warn)

        # s8 — 천 개의 경로는 분포 전체를 보여 주고 EPE(평균)·PFE(상위 분위)를 낸다
        walks = random_walks(40, 36, seed=21, spread=2.05)
        xs = np.linspace(0, 1, 37)
        fan = VGroup(*[line(R, xs, row, PRIMARY, width=2.2, opacity=0.3 + 0.5 * ((k * 3) % 7) / 6)
                       for k, row in enumerate(walks)])
        ends = VGroup(*[Dot(R(1, row[-1]), radius=0.045, color=PRIMARY, fill_opacity=0.85) for row in walks])
        endpoints = walks[:, -1]
        counts, edges = np.histogram(endpoints, bins=np.linspace(-2.3, 2.3, 15))
        lengths = np.where(counts > 0, 0.06 + 0.6 * counts / counts.max(), 0.0)
        bars = VGroup(*[
            Rectangle(width=R.sx * length, height=0.115, stroke_width=0, fill_color=PRIMARY, fill_opacity=0.8)
            .move_to(R(1.08, (edges[i] + edges[i + 1]) / 2), aligned_edge=LEFT)
            for i, length in enumerate(lengths) if length > 0
        ])
        epe, pfe = float(np.mean(np.maximum(endpoints, 0))), float(np.percentile(endpoints, 95))
        cross = DashedLine(R(1.0, -2.35), R(1.0, 2.4), dash_length=0.07, stroke_width=1.6, color=HIGHLIGHT)
        epe_m = Line(R(1.02, epe), R(1.75, epe), stroke_width=2.4, color=SECONDARY)
        pfe_m = Line(R(1.02, pfe), R(1.75, pfe), stroke_width=2.4, color=HIGHLIGHT)
        epe_lbl = txt("EPE = 평균", 17, SECONDARY, BOLD).move_to(R(1.84, epe), aligned_edge=LEFT)
        pfe_lbl = txt("PFE = 상위 분위", 17, HIGHLIGHT, BOLD).move_to(R(1.84, pfe), aligned_edge=LEFT)

        self.go(self.frac("s8", 0.3), lagged(fan, Create))
        self.track(fan)
        self.appear(self.frac("s8", 0.4), ends, shift=None, scale=0.4)
        self.go(self.frac("s8", 0.47), Create(cross))
        self.track(cross)
        self.go(self.frac("s8", 0.66), lagged(bars, GrowFromEdge, ratio=0.15, edge=LEFT))
        self.track(bars)
        self.go(self.frac("s8", 0.8), Create(epe_m), FadeIn(epe_lbl, shift=LEFT * 0.1))
        self.go(self.frac("s8", 0.93), Create(pfe_m), FadeIn(pfe_lbl, shift=LEFT * 0.1))
        self.track(epe_m, epe_lbl, pfe_m, pfe_lbl)

        # s9 — 성능: Bump & Revalue 48초 → AAD 2초
        strip_title = txt("CVA 민감도 계산 시간", 20, TEXT, BOLD).move_to([-5.9, -1.66, 0], aligned_edge=LEFT)
        divider = Line([-5.9, -1.42, 0], [5.9, -1.42, 0], stroke_width=1.0, color=RULE)
        labels = VGroup(txt("Bump & Revalue", 17, CONTRAST).move_to([-3.95, -2.06, 0], aligned_edge=RIGHT),
                        txt("AAD", 17, SECONDARY).move_to([-3.95, -2.47, 0], aligned_edge=RIGHT))
        bar1 = Rectangle(width=5.0, height=0.24, stroke_width=0, fill_color=CONTRAST, fill_opacity=0.8)
        bar1.move_to([-3.75, -2.06, 0], aligned_edge=LEFT)
        bar2 = Rectangle(width=0.22, height=0.24, stroke_width=0, fill_color=SECONDARY, fill_opacity=0.9)
        bar2.move_to([-3.75, -2.47, 0], aligned_edge=LEFT)
        val1 = txt("48초", 22, CONTRAST, BOLD).move_to([1.4, -2.06, 0], aligned_edge=LEFT)
        val2 = txt("2초", 22, SECONDARY, BOLD).move_to([-3.38, -2.47, 0], aligned_edge=LEFT)
        speed = overlay_pill("24배 빠름", 24, HIGHLIGHT, BOLD).move_to([4.75, -2.26, 0])

        self.hold(self.at("s9") - 0.2)
        self.vanish(self.at("s9") + 0.05, warn)
        self.appear(self.at("s9") + 0.35, strip_title, divider, labels, shift=None)
        self.go(self.frac("s9", 0.58), GrowFromEdge(bar1, LEFT), FadeIn(val1, shift=LEFT * 0.1))
        self.go(self.frac("s9", 0.74), GrowFromEdge(bar2, LEFT), FadeIn(val2, shift=LEFT * 0.1))
        self.track(bar1, bar2, val1, val2)
        self.appear(self.frac("s9", 0.9), speed, shift=UP * 0.1)

    # ══ 04 ORE 파이프라인 · XML 구조 ═══════════════════════════════════════
    def pipeline_card(self, title, lines, accent, x):
        c = np.array([x, 0.55, 0.0])
        box = rrect(2.6, 2.45, stroke=accent, stroke_width=1.6, fill=CARD, fill_opacity=0.9).move_to(c)
        bar = RoundedRectangle(corner_radius=0.05, width=2.6, height=0.1, stroke_width=0,
                               fill_color=accent, fill_opacity=1.0).move_to(box.get_top())
        t = fit(txt(title, 21, accent, BOLD), 2.3).move_to(box.get_top() + DOWN * 0.5)
        body = VGroup(*[fit(txt(s, 16, color), 2.3) for s, color in lines])
        body.arrange(DOWN, buff=0.16).move_to(box.get_top() + DOWN * 1.5)
        return VGroup(box, bar, t, body)

    def chapter4(self):
        xs = [-4.65, -1.55, 1.55, 4.65]
        soft, muted = TEXT_SOFT, MUTED
        cards = VGroup(
            self.pipeline_card("1. 입력 데이터",
                               [("포트폴리오 · 포지션", soft), ("시장 데이터", soft), ("곡선 · 변동성 · FX", muted)],
                               SECONDARY, xs[0]),
            self.pipeline_card("2. simulation.xml",
                               [("Parameters", XML), ("CrossAssetModel", XML), ("Market", XML)], XML, xs[1]),
            self.pipeline_card("3. 엔진 산출물",
                               [("NPV 큐브", soft), ("경로 × 시간 × 거래", muted), ("시나리오 시장", muted)],
                               PRIMARY, xs[2]),
            self.pipeline_card("4. 실무 활용",
                               [("익스포저 EPE · PFE", soft), ("XVA (CVA · FVA)", soft), ("동적 증거금 DIM", muted)],
                               HIGHLIGHT, xs[3]),
        )
        arrows = [arrow(-3.27, -2.93, 0.55), arrow(-0.17, 0.17, 0.55), arrow(2.93, 3.27, 0.55)]

        # simulation.xml 세 블록 상세 (s11)
        chip_specs = [("Parameters", "경로 수 · 시드 · 시간 그리드"),
                      ("CrossAssetModel", "금리 · FX · 주식 · 상관관계"),
                      ("Market", "곡선 · 변동성 표면 변환")]
        chips = VGroup(*[
            VGroup(
                rrect(3.72, 0.86, stroke=XML, stroke_width=1.4, fill="#121A33", fill_opacity=0.95).move_to([cx, -1.32, 0]),
                txt(name, 19, XML, BOLD).move_to([cx, -1.12, 0]),
                fit(txt(desc, 15, TEXT_SOFT), 3.4).move_to([cx, -1.52, 0]),
            )
            for (name, desc), cx in zip(chip_specs, (-4.12, 0.0, 4.12))
        ])
        summary = overlay_pill("simulation.xml 세 블록 → NPV 큐브 → EPE · PFE · XVA", 23, PRIMARY, BOLD) \
            .move_to([0, -1.32, 0])

        self.transition("s9", 4)

        # s10 — 입력 데이터 → simulation.xml → 엔진
        self.appear(self.frac("s10", 0.14), cards[0], shift=UP * 0.15)
        self.go(self.frac("s10", 0.24), GrowArrow(arrows[0]))
        self.track(arrows[0])
        self.appear(self.frac("s10", 0.55), cards[1], shift=UP * 0.15)
        self.go(self.frac("s10", 0.82), GrowArrow(arrows[1]))
        self.track(arrows[1])

        # s11 — 세 블록이 각각 무엇을 정하는가
        self.hold(self.at("s11"))
        self.go(self.frac("s11", 0.08), cards[0].animate.set_opacity(0.45))
        for chip, f in zip(chips, (0.14, 0.36, 0.47)):
            self.appear(self.frac("s11", f), chip, shift=UP * 0.1)
        self.go(self.frac("s11", 0.74), Indicate(chips[0], color=TEXT, scale_factor=1.05),
                Indicate(chips[1], color=TEXT, scale_factor=1.05))
        self.go(self.frac("s11", 0.92), Indicate(chips[2], color=TEXT, scale_factor=1.05))

        # s12 — 엔진 산출물(NPV 큐브) → 실무 활용, 요약 필로 마무리
        self.hold(self.at("s12"))
        self.go(self.frac("s12", 0.12), FadeOut(chips), cards[0].animate.set_opacity(1.0))
        self.untrack(chips)
        self.appear(self.frac("s12", 0.3), cards[2], shift=UP * 0.15)
        self.go(self.frac("s12", 0.4), GrowArrow(arrows[2]))
        self.track(arrows[2])
        self.appear(self.frac("s12", 0.55), cards[3], shift=UP * 0.15)
        self.appear(self.frac("s12", 0.82), summary, shift=UP * 0.15)
