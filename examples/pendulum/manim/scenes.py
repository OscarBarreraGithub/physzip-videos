# The pendulum example in the Manim style: the same narration as the canvas scenes, drawn as one Manim scene.
# Build it with:  STYLE=manim ./video sheet pendulum   and   STYLE=manim ./video render pendulum
import numpy as np
from narrated import *


class Video(Narrated):
    folder = __file__

    def pendulum(self, x, top, length, amp, period=2.0, color=ACCENT, angle=None):
        """A swinging pendulum. Fade it with p.alpha; p.at() is where the weight is and p.angle() its angle now."""
        pivot, alpha = np.array([x, top, 0.0]), ValueTracker(0)
        angle = angle or (lambda: amp * np.cos(TAU * self.clock() / period))
        at = lambda: pivot + length * np.array([np.sin(angle()), -np.cos(angle()), 0.0])
        p = VGroup(
            always_redraw(lambda: Line(pivot + LEFT * 0.35, pivot + RIGHT * 0.35, color=QUIET, stroke_width=4, stroke_opacity=alpha.get_value())),
            always_redraw(lambda: Line(pivot, at(), color=WHITE, stroke_width=3, stroke_opacity=alpha.get_value())),
            always_redraw(lambda: Dot(at(), radius=0.17, color=color, fill_opacity=alpha.get_value())))
        p.alpha, p.at, p.angle, p.pivot = alpha, at, angle, pivot
        self.add(p)
        return p

    def force(self, p, scale):
        """An arrow from the weight toward the middle, as long as the weight is far from it."""
        def draw():
            a = p.angle()
            pull = -scale * a * np.array([np.cos(a), np.sin(a), 0.0])
            if np.linalg.norm(pull) < 0.22:
                return VMobject()
            return Arrow(p.at(), p.at() + pull, buff=0, color=KEY, stroke_width=6, max_tip_length_to_length_ratio=0.3)
        return always_redraw(draw)

    def words(self, s, where, color=WHITE, size=30):
        return Text(s, font=SERIF, slant=ITALIC, font_size=size, color=color).move_to(where)

    def label(self, s, where, color=ACCENT):
        return Text(s, font=SANS, weight=SEMIBOLD, font_size=22, color=color).move_to(where)

    def show(self, *ps, t=0.35):
        self.play(*[p.alpha.animate.set_value(1) for p in ps], run_time=t)

    def construct(self):
        # 1. The observation: every swing takes the same time, for a narrow swing and a wide one
        title = Text("Why a pendulum keeps time", font=SERIF, font_size=54).move_to(UP * 3.2)
        first = self.pendulum(0, 2.2, 3.6, 0.14)
        first.alpha.set_value(1)
        self.add(title)
        self.at_word("1.2", "few", lead=0.3)
        few = self.label("A FEW DEGREES TO EITHER SIDE", [0, -2.2, 0])
        self.play(FadeIn(few), run_time=0.4)
        self.at("1.3", lead=0.4)
        self.play(FadeOut(few), first.alpha.animate.set_value(0), run_time=0.35)
        self.remove(first)
        narrow, wide = self.pendulum(-2.6, 2.2, 3.6, 0.07), self.pendulum(2.6, 2.2, 3.6, 0.14)
        self.show(narrow, wide)
        self.at_word("1.3", "wide", lead=0.2)
        l_wide = self.label("WIDE", [2.6, -2.2, 0])
        self.play(FadeIn(l_wide), run_time=0.3)
        self.at_word("1.3", "same", lead=0.3)
        same = self.words("the same time", DOWN * 3.1, KEY)
        self.play(FadeIn(same, shift=UP * 0.15), run_time=0.3)
        self.at_word("1.3", "narrow", lead=0.2)
        l_narrow = self.label("NARROW", [-2.6, -2.2, 0])
        self.play(FadeIn(l_narrow), run_time=0.3)

        # 2. The pull toward the middle, in proportion to the distance while the swing is small
        self.at("2.1", lead=0.45)
        self.play(*[FadeOut(m) for m in (title, l_wide, l_narrow, same)], narrow.alpha.animate.set_value(0), wide.alpha.animate.set_value(0), run_time=0.4)
        self.remove(narrow, wide)
        t2 = self.cs("2.1")
        one = self.pendulum(-3.6, 3.3, 5.0, 0, angle=lambda: 0.12 + 0.1 * np.sin(1.1 * (self.clock() - t2)))
        self.show(one, t=0.3)
        self.at_word("2.1", "pulls")
        arrow = self.force(one, 9.0)
        self.add(arrow)
        self.at_word("2.1", "middle", lead=0.3)
        middle = DashedLine([-3.6, 3.3, 0], [-3.6, -2.3, 0], color=QUIET, stroke_width=2, dash_length=0.12)
        l_middle = self.label("THE MIDDLE", [-3.6, -2.65, 0], QUIET)
        self.play(Create(middle), FadeIn(l_middle), run_time=0.5)
        self.at_word("2.2", "small", lead=0.5)
        ax = Axes(x_range=[0, 1, 1], y_range=[0, 1, 1], x_length=4.6, y_length=3.0, tips=False,
                  axis_config={"color": QUIET, "stroke_width": 2, "include_ticks": False}).move_to([2.9, 0.1, 0])
        l_small = self.label("WHILE THE SWING IS SMALL", [2.9, 2.75, 0])
        x_name = self.words("distance from the middle", ax.c2p(0.5, 0) + DOWN * 0.45, QUIET, 24)
        y_name = self.words("force", ax.c2p(0, 1) + UP * 0.3, KEY, 24)
        self.play(Create(ax), FadeIn(l_small), FadeIn(x_name), FadeIn(y_name), run_time=0.6)
        self.at_word("2.2", "proportion", lead=0.3)
        line = Line(ax.c2p(0, 0), ax.c2p(1, 0.85), color=KEY, stroke_width=5)
        self.play(Create(line), run_time=0.9)

        # 3. A narrow swing and one twice as wide: twice the distance, twice the force, twice the speed, the same time
        self.at("3.1", lead=0.45)
        self.remove(arrow)
        self.play(*[FadeOut(m) for m in (middle, l_middle, ax, l_small, x_name, y_name, line)], one.alpha.animate.set_value(0), run_time=0.4)
        self.remove(one)
        narrow, wide = self.pendulum(-4.4, 3.3, 4.6, 0.11), self.pendulum(4.4, 3.3, 4.6, 0.22)
        self.show(narrow, wide, t=0.3)
        self.at_word("3.1", "narrow", lead=0.1)
        l_narrow = self.label("NARROW", [-4.4, -2.1, 0])
        self.play(FadeIn(l_narrow), run_time=0.3)
        self.at_word("3.1", "twice", lead=0.2)
        l_wide = self.label("TWICE AS WIDE", [4.4, -2.1, 0])
        self.play(FadeIn(l_wide), run_time=0.3)
        self.at_word("3.2", "distance", lead=0.3)
        steps = [self.words(s, [0, y, 0]) for s, y in (("twice the distance", 1.6), ("twice the force", 0.8), ("twice the speed", 0.0))]
        self.play(FadeIn(steps[0], shift=UP * 0.15), run_time=0.3)
        self.at_word("3.2", "force", lead=0.1)
        arrows = [self.force(narrow, 6.0), self.force(wide, 6.0)]
        self.add(*arrows)
        self.at_word("3.2", "strong", lead=0.5)
        self.play(FadeIn(steps[1], shift=UP * 0.15), run_time=0.3)
        self.at_word("3.2", "fast", lead=0.5)
        self.play(FadeIn(steps[2], shift=UP * 0.15), run_time=0.3)
        self.at_word("3.3", "time", lead=0.3)
        same = self.words("the same time", [0, -1.1, 0], KEY)
        self.play(FadeIn(same, shift=UP * 0.15), run_time=0.4)

        # 4. The period is the time over and back. The formula is shown and not read aloud.
        self.at("4.1", lead=0.45)
        self.remove(*arrows)
        self.play(*[FadeOut(m) for m in (l_narrow, l_wide, same, *steps)], narrow.alpha.animate.set_value(0), wide.alpha.animate.set_value(0), run_time=0.4)
        self.remove(narrow, wide)
        t4 = self.cs("4.1") - 0.2
        long = self.pendulum(-4.4, 3.3, 4.8, 0, angle=lambda: 0.2 * np.cos(TAU * (self.clock() - t4) / 2.2))
        self.show(long, t=0.3)
        self.until(t4 + 1.1 - 0.15, "over")
        over = self.label("OVER", [-5.6, -2.2, 0], KEY)
        self.play(FadeIn(over), run_time=0.3)
        self.until(t4 + 2.2 - 0.3, "back")
        back = self.label("AND BACK", [-3.2, -2.2, 0], KEY)
        l_period = self.label("THE PERIOD", [2.9, 3.1, 0])
        meaning = self.words("the time to swing over and come back", [2.9, 2.5, 0], QUIET, 26)
        self.play(FadeIn(back), FadeIn(l_period), FadeIn(meaning), run_time=0.4)

        # 5. It depends on the length and on gravity. Weaker gravity, slower swing.
        self.at_word("5.1", "depends", lead=0.3)
        eq = MathTypst("T = 2 pi sqrt(L / g)", font_size=92).move_to([2.9, 0.7, 0])
        self.play(FadeOut(over), FadeOut(back), Write(eq), run_time=1.2)
        self.at_word("5.1", "length", lead=0.2)
        l_length = self.label("LENGTH", [-5.7, 1.0, 0])
        self.play(FadeIn(l_length), run_time=0.3)
        self.at_word("5.1", "gravity", lead=0.3)
        g_arrow = Arrow([-2.9, 0.2, 0], [-2.9, -1.2, 0], buff=0, color=SECOND, stroke_width=6)
        l_gravity = self.label("GRAVITY", [-2.9, 0.5, 0], SECOND)
        symbols = self.words("L is the length, g is the strength of gravity", [2.9, -0.95, 0], QUIET, 24)
        self.play(GrowArrow(g_arrow), FadeIn(l_gravity), FadeIn(symbols), run_time=0.4)
        self.at_word("5.2", "Weaker", lead=0.1)
        weaker = VGroup(self.words("weaker gravity gives a slower swing,", ORIGIN, SECOND, 28),
                        self.words("as on the Moon", ORIGIN, SECOND, 28)).arrange(DOWN, buff=0.16).move_to([2.9, -2.3, 0])
        self.play(FadeIn(weaker, shift=UP * 0.15), run_time=0.3)

        # 6. A longer string, a slower swing. The square root: four times the length, twice the time.
        self.at("6.1", lead=0.5)
        short = self.pendulum(-6.3, 3.3, 1.2, 0.2, period=1.1, color=KEY)
        self.play(*[FadeOut(m) for m in (l_period, meaning, l_length, g_arrow, l_gravity, symbols, weaker)], short.alpha.animate.set_value(1),
                  eq.animate.scale(0.55).move_to([3.0, 2.9, 0]), run_time=0.5)
        ax = Axes(x_range=[0, 4.6, 1], y_range=[0, 2.5, 1], x_length=5.0, y_length=3.0, tips=False,
                  axis_config={"color": QUIET, "stroke_width": 2, "include_ticks": False}).move_to([3.0, -0.6, 0])
        x_name = self.words("length", ax.c2p(4.6, 0) + DOWN * 0.4 + LEFT * 0.4, QUIET, 24)
        y_name = self.words("period", ax.c2p(0, 2.5) + UP * 0.3, QUIET, 24)
        self.at_word("6.1", "slower", lead=0.6)
        self.play(Create(ax), FadeIn(x_name), FadeIn(y_name), run_time=0.6)
        self.at_word("6.2", "square", lead=0.3)
        curve = ax.plot(lambda x: np.sqrt(x), x_range=[0, 4.6, 0.02], color=WHITE, stroke_width=5)
        self.play(Create(curve), run_time=1.0)
        self.at("6.3")
        d1 = Dot(ax.c2p(1, 1), radius=0.09, color=ACCENT)
        guide1 = VGroup(DashedLine(ax.c2p(1, 0), ax.c2p(1, 1), color=ACCENT, stroke_width=2), DashedLine(ax.c2p(1, 1), ax.c2p(0, 1), color=ACCENT, stroke_width=2))
        self.play(FadeIn(d1), FadeIn(guide1), run_time=0.3)
        self.at_word("6.3", "four", lead=0.1)
        up4 = DashedLine(ax.c2p(4, 0), ax.c2p(4, 2), color=KEY, stroke_width=2)
        four = self.words("four times as long", ax.c2p(4, 0) + DOWN * 0.95, KEY, 26)
        self.play(Create(up4), FadeIn(four), run_time=0.4)
        self.at_word("6.3", "twice", lead=0.2)
        across4, d4 = DashedLine(ax.c2p(4, 2), ax.c2p(0, 2), color=KEY, stroke_width=2), Dot(ax.c2p(4, 2), radius=0.09, color=KEY)
        twice = self.words("twice the time", ax.c2p(0, 2) + LEFT * 1.45, KEY, 26)
        self.play(Create(across4), FadeIn(d4), FadeIn(twice), run_time=0.4)

        # 7. Summary: the formula, with a narrow swing and a wide one again
        self.at("7.1", lead=0.45)
        self.play(*[FadeOut(m) for m in (ax, x_name, y_name, curve, d1, guide1, up4, four, across4, d4, twice)], long.alpha.animate.set_value(0),
                  short.alpha.animate.set_value(0), eq.animate.scale(2.0).move_to([0, 0.3, 0]), run_time=0.45)
        self.remove(long, short)
        left, right = self.pendulum(-5.2, 2.6, 3.6, 0.08), self.pendulum(5.2, 2.6, 3.6, 0.16)
        small_swings = self.label("FOR SMALL SWINGS", [0, 2.2, 0])
        self.play(left.alpha.animate.set_value(1), right.alpha.animate.set_value(1), FadeIn(small_swings), run_time=0.4)
        self.at_word("7.1", "length", lead=0.3)
        set_by = self.words("set by the length and by gravity", [0, -1.9, 0])
        self.play(FadeIn(set_by, shift=UP * 0.15), run_time=0.4)
        self.at("7.2", lead=0.1)
        width = self.words("the width of the swing does not change it", [0, -2.7, 0], KEY)
        self.play(FadeIn(width, shift=UP * 0.15), Indicate(eq, color=KEY, scale_factor=1.05), run_time=0.8)
        self.to_end()
