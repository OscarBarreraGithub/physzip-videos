"""The pendulum example on a whiteboard. Build it with: STYLE=whiteboard ./video sheet pendulum"""
from board import *


def build(b):
    cs, cw = b.cs, b.cw
    swing = lambda amp, period=2.0, t0=0.0: (lambda t: amp * math.cos(2 * math.pi * (t - t0) / period))

    # 1. The observation
    t2 = cs("2.1") - 0.45
    b.draw(Line((1080, 70), (1840, 70), stroke_style=pen(INK, 5)), at=0.1, duration=0.5)
    a = swing(0.08)
    b.moving(lambda t: pendulum(1280, 70, 600, a(t), RED), 0, t2 + 0.3)
    b.write("the same time", 110, 120, at=cw("1.1", "same") - 0.5, size=180, color=BLUE)
    b.write("for every swing", 110, 330, at=cw("1.1", "every") - 0.4, size=180, color=BLUE)
    b.write("small swings, a few degrees each way", 110, 820, at=cw("1.2", "small") - 0.2, size=90)
    w = swing(0.16)
    b.moving(lambda t: pendulum(1640, 70, 600, w(t), BLUE), cs("1.3") - 0.2, t2 + 0.3)
    b.write("wide", 1640, 740, at=cw("1.3", "wide") - 0.2, size=80, anchor="center")
    b.write("narrow", 1280, 740, at=cw("1.3", "narrow") - 0.2, size=80, anchor="center")

    # 2. The pull toward the middle
    b.wipe(t2)
    t3 = cs("3.1") - 0.45
    p = swing(0.24, 4.4, t2)
    b.draw(Line((1100, 70), (1700, 70), stroke_style=pen(INK, 5)), at=t2 + 0.5, duration=0.4)
    b.draw(Line((1400, 70), (1400, 860), stroke_style=pen((0.6, 0.6, 0.6), 2)), at=t2 + 0.6, duration=0.5)
    b.write("middle", 1400, 880, at=t2 + 0.9, size=80, anchor="center")

    def pulled(t):
        ang = p(t)
        bx, by = 1400 + 600 * math.sin(ang), 70 + 600 * math.cos(ang)
        parts = [pendulum(1400, 70, 600, ang, BLUE)]
        if t > cw("2.1", "pulls") and abs(bx - 1400) > 24:      # the pull: an arrow toward the middle, as long as the distance
            parts.append(Arrow((bx, by + 70), (bx - 0.75 * (bx - 1400), by + 70), arrow_head_size=18, stroke_style=pen(RED, 6)))
        return DrawableGroup(parts)
    b.moving(pulled, t2 + 0.5, t3 + 0.3)
    b.write("gravity pulls the weight", 110, 150, at=cw("2.1", "gravity"), size=130, color=BLUE)
    b.write("back toward the middle", 110, 330, at=cw("2.1", "back") - 0.3, size=130, color=BLUE)
    b.write("farther from the middle,", 110, 600, at=cw("2.2", "force") - 0.3, size=100, color=RED)
    b.write("a stronger pull", 110, 730, at=cw("2.2", "distance") - 0.5, size=100, color=RED)

    # 3. A narrow swing and a wide one
    b.wipe(t3)
    t4 = cs("4.1") - 0.45
    b.write("narrow swing", 900, 90, at=cw("3.1", "narrow") - 0.3, size=90, anchor="center")
    b.write("twice as wide", 1420, 90, at=cw("3.1", "twice") - 0.3, size=90, anchor="center")
    b.draw(Line((140, 230), (1780, 230), stroke_style=pen(INK, 4)), at=cs("3.1") + 0.3, duration=0.6)
    rows = [("distance", 270, cs("3.2") + 0.1, cw("3.2", "distance"), INK),
            ("force", 440, cw("3.2", "force") - 0.3, cw("3.2", "twice", 2), RED),
            ("speed", 610, cw("3.2", "moves") - 0.3, cw("3.2", "twice", 3), BLUE)]
    for name, y, t_name, t_val, color in rows:
        b.write(name, 180, y, at=t_name, size=120, color=color)
        b.write("1", 900, y, at=t_val - 0.1, size=130, color=color, anchor="center")
        b.write("2", 1420, y, at=t_val + 0.1, size=130, color=color, anchor="center")
    b.write("time", 180, 800, at=cw("3.3", "time") - 0.6, size=120, color=GREEN)
    b.write("the same", 1160, 790, at=cw("3.3", "time") - 0.1, size=150, color=GREEN, anchor="center", duration=0.5)
    b.draw(Line((950, 985), (1370, 985), stroke_style=pen(GREEN, 6)), at=cw("3.3", "same"), duration=0.3)

    # 4. What sets the period
    b.wipe(t4)
    t6 = cs("6.1") - 0.4
    q = swing(0.16, 2.0, t4)
    b.draw(Line((1300, 70), (1820, 70), stroke_style=pen(INK, 5)), at=t4 + 0.5, duration=0.4)
    b.moving(lambda t: pendulum(1560, 70, 560, q(t), RED), t4 + 0.5, t6 + 0.3)
    b.write("the time to swing over and come back", 110, 100, at=cs("4.1") + 0.2, size=90)
    b.write("the period", 110, 220, at=cw("4.1", "period") - 0.6, size=220, color=BLUE)
    b.write("it depends on two things", 110, 520, at=cw("5.1", "two") - 0.3, size=90)
    b.write("1. the length of the string", 170, 640, at=cw("5.1", "length") - 0.4, size=100, color=GREEN)
    b.write("2. the strength of gravity", 170, 770, at=cw("5.1", "gravity") - 0.5, size=100, color=RED)
    b.write("weaker gravity, slower swing, as on the Moon", 230, 910, at=cw("5.2", "weaker"), size=80, color=RED)

    # 6. The length
    b.wipe(t6)
    t7 = cs("7.1") - 0.45
    s, l = swing(0.16, 1.3, t6), swing(0.16, 2.6, t6)
    b.draw(Line((1060, 70), (1840, 70), stroke_style=pen(INK, 5)), at=t6 + 0.5, duration=0.4)
    b.moving(lambda t: pendulum(1240, 70, 170, s(t), GREEN, 30), t6 + 0.5, t7 + 0.3)
    b.moving(lambda t: pendulum(1620, 70, 680, l(t), GREEN, 30), t6 + 0.5, t7 + 0.3)
    b.write("short", 1240, 310, at=t6 + 0.9, size=80, anchor="center")
    b.write("4 times as long", 1620, 850, at=cw("6.3", "four") - 0.2, size=80, anchor="center")
    b.write("a longer string,", 110, 110, at=cw("6.1", "longer") - 0.3, size=150, color=GREEN)
    b.write("a slower swing", 110, 290, at=cw("6.1", "slower") - 0.5, size=150, color=GREEN)
    b.equation("period", 460, 640, height=240, at=cw("6.2", "square") - 0.8)
    b.write("4 times the length, twice the period", 110, 860, at=cw("6.3", "twice") - 0.9, size=90, color=BLUE)

    # 5. Summary
    b.wipe(t7)
    n, wd = swing(0.08, 2.0, t7), swing(0.16, 2.0, t7)
    b.moving(lambda t: pendulum(240, 0, 560, n(t), BLUE), t7 + 0.5, b.duration)
    b.moving(lambda t: pendulum(1680, 0, 560, wd(t), RED), t7 + 0.5, b.duration)
    b.write("for small swings", 960, 70, at=cs("7.1") + 0.1, size=110, color=BLUE, anchor="center")
    b.equation("period", 960, 430, height=300, at=cs("7.1") + 0.5)
    b.write("set by the length and by gravity", 960, 660, at=cw("7.1", "length") - 0.6, size=100, anchor="center")
    b.write("the width of the swing does not change it", 960, 820, at=cs("7.2") - 0.2, size=100, color=RED, anchor="center")
