"""Regenerate the profile terminal card: python assets/make_card.py

Edit the text below, run this script, and commit the three SVG files.
Also update the alt text of the card in README.md.
"""

from html import escape
from pathlib import Path

COMMAND = "python train.py --model tanweer --resume"
EPOCHS = [  # years, role, place, details, still running?
    ("2018–22", "B.Tech, Electrical & Electronics", "BIT Mesra", [], False),
    ("2022–26", "ML → Senior ML Engineer", "Fi Money",
     ["Fraud & AML · Acquisitions · Video KYC", "MLOps · Real-time & Batch AI systems"], False),
    ("2026–now", "MS in Artificial Intelligence", "NTU Singapore", [], True),
]
RESULTS = [
    ("eval", ["RBI Hackathon: 1st prize", "Hackathon mentor: 100+ developers", "LeetCode: 260+ solved"]),
    ("next", ["AI Agents", "AI safety", "open-source AI"]),
]

THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", border="#30363d", fg="#e6edf3", dim="#8b949e",
                 green="#3fb950", blue="#58a6ff", yellow="#d29922"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", border="#d0d7de", fg="#1f2328", dim="#59636e",
                  green="#1a7f37", blue="#0969da", yellow="#9a6700"),
}


class Card:
    def __init__(self, theme, width, size):
        self.c, self.width, self.size = THEMES[theme], width, size
        self.parts, self.clock = [], 0.2

    def line(self, y, *spans, pause=0.08):
        """Type one line. Each span is (x, colour, text) or (x, colour, text, "bold")."""
        length = sum(len(s[2]) for s in spans)
        duration = max(0.2, length * 0.014)
        bold = ' font-weight="600"'
        body = "".join(
            f'<tspan x="{s[0]}" fill="{self.c[s[1]]}"{bold if len(s) > 3 else ""}>{escape(s[2])}</tspan>'
            for s in spans
        )
        self.parts.append(
            f'<text class="line" y="{y}" style="animation-duration:{duration:.2f}s;'
            f'animation-delay:{self.clock:.2f}s;animation-timing-function:steps({length})">{body}</text>'
        )
        self.clock += duration + pause

    def highlight(self, y, height):
        """Mark the epoch that is still running."""
        self.parts.append(
            f'<g class="fade" style="animation-delay:{self.clock:.2f}s">'
            f'<rect x="1" y="{y}" width="{self.width - 2}" height="{height}" fill="{self.c["yellow"]}" '
            f'fill-opacity="0.1"/><rect x="1" y="{y}" width="3" height="{height}" fill="{self.c["yellow"]}"/></g>'
        )

    def loss_curve(self, x, y, w, h):
        """A decorative falling curve with one dot per epoch. It plots no real data."""
        c, k = self.c, self.clock
        points = [(0.17, 0.52), (0.5, 0.81), (0.93, 0.93)]
        path = (f"M{x},{y + 4} C{x + w * .06:.1f},{y + h * .42:.1f} {x + w * .12:.1f},{y + h * .47:.1f} "
                f"{x + w * .17:.1f},{y + h * .52:.1f} S{x + w * .36:.1f},{y + h * .76:.1f} "
                f"{x + w * .5:.1f},{y + h * .81:.1f} S{x + w * .78:.1f},{y + h * .92:.1f} "
                f"{x + w * .93:.1f},{y + h * .93:.1f}")
        self.parts.append(
            f'<path d="M{x},{y} V{y + h} H{x + w}" fill="none" stroke="{c["border"]}"/>'
            f'<text x="{x + w}" y="{y + 12}" text-anchor="end" font-size="{self.size - 2}" '
            f'fill="{c["dim"]}">loss: still decreasing</text>'
            f'<path class="curve" pathLength="1" d="{path}" fill="none" stroke="{c["blue"]}" '
            f'stroke-width="2.5" stroke-linecap="round" style="animation-delay:{k:.2f}s"/>'
        )
        for i, (px, py) in enumerate(points):
            colour = c["yellow"] if EPOCHS[i][4] else c["green"]
            cx, cy = f"{x + w * px:.1f}", f"{y + h * py:.1f}"
            if EPOCHS[i][4]:
                self.parts.append(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="9" fill="{colour}"/>')
            self.parts.append(
                f'<circle class="fade" cx="{cx}" cy="{cy}" r="4.5" fill="{colour}" stroke="{c["bg"]}" '
                f'stroke-width="1.5" style="animation-delay:{k + 1.4 * px:.2f}s"/>'
            )

    def svg(self, height, cursor):
        c, w = self.c, self.width
        dots = "".join(f'<circle cx="{22 + i * 20}" cy="18" r="6" fill="{f}"/>'
                       for i, f in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
        # Without animation support, or with reduced motion, everything is simply visible.
        # Keep fill-mode "backwards": a clip-path left on after typing cuts off line ends in Safari.
        style = f"""
.line {{ animation-name: type; animation-fill-mode: backwards; }}
.fade {{ animation: fade .4s backwards; }}
.curve {{ stroke-dasharray: 1; animation: draw 1.4s ease-out backwards; }}
.pulse {{ opacity: .25; animation: pulse 2s ease-in-out {self.clock + 1.4:.2f}s infinite backwards; }}
.cursor {{ opacity: 0; animation: blink 1.1s steps(1) {self.clock:.2f}s infinite; }}
@keyframes type {{ from {{ clip-path: inset(-20% 100% -20% 0); }} to {{ clip-path: inset(-20% -5% -20% 0); }} }}
@keyframes fade {{ from {{ opacity: 0; }} }}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes pulse {{ 0%, 100% {{ opacity: 0; }} 50% {{ opacity: .35; }} }}
@keyframes blink {{ 0% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .line, .fade, .curve, .pulse, .cursor {{ animation: none; }} .cursor {{ opacity: 1; }} }}
"""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}" '
            f'font-size="{self.size}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">\n'
            f"<style>{style}</style>\n"
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{height - 1}" rx="10" fill="{c["bg"]}"/>\n'
            f'<path d="M0.5,36 V10.5 a10,10 0 0 1 10,-10 H{w - 10.5} a10,10 0 0 1 10,10 V36 Z" fill="{c["bar"]}"/>\n'
            f'<path d="M0.5,36 H{w - 0.5}" stroke="{c["border"]}"/>\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{height - 1}" rx="10" fill="none" stroke="{c["border"]}"/>\n'
            f'{dots}\n<text x="{w / 2}" y="23" text-anchor="middle" font-size="13" fill="{c["dim"]}">tanweer: ~/career</text>\n'
            + "\n".join(self.parts)
            + f'\n<rect class="cursor" x="{cursor[0]}" y="{cursor[1] - self.size + 2}" width="8" '
            f'height="{self.size + 2}" fill="{c["fg"]}"/>\n</svg>\n'
        )


def status(running):
    return ("yellow", "▶ training") if running else ("green", "✔ saved")


def desktop(theme):
    card = Card(theme, 800, 15)
    card.line(70, (24, "green", "$"), (42, "fg", COMMAND), pause=0.3)
    y = 112
    for i, (years, role, place, details, running) in enumerate(EPOCHS, 1):
        if running:
            card.highlight(y - 23, 36)
        card.line(y, (24, "dim", f"epoch {i}/{len(EPOCHS)}"), (124, "dim", years), (214, "fg", role, "bold"),
                  (530, "blue", place), (680, *status(running)))
        for detail in details:
            y += 23
            card.line(y, (214, "dim", detail))
        y += 36
    top = y + 14
    card.loss_curve(440, top - 14, 336, 150)
    y = top
    for label, values in RESULTS:
        for j, value in enumerate(values):
            card.line(y, *([(24, "dim", label)] if j == 0 else []), (84, "fg", value))
            y += 25
        y += 10
    y -= 10
    card.line(y + 4, (24, "green", "$"))
    return card.svg(y + 26, (42, y + 4))


def mobile(theme):
    card = Card(theme, 360, 14)
    command, resume = COMMAND.rsplit(" ", 1)
    card.line(64, (16, "green", "$"), (32, "fg", command))
    card.line(86, (48, "fg", resume), pause=0.3)
    y = 124
    for i, (years, role, place, details, running) in enumerate(EPOCHS, 1):
        if running:
            card.highlight(y - 21, 76)
        card.line(y, (16, "dim", f"epoch {i}/{len(EPOCHS)} · {years}"), (250, *status(running)))
        card.line(y + 22, (16, "fg", role, "bold"))
        card.line(y + 44, (16, "blue", place))
        y += 44
        for detail in details:
            y += 22
            card.line(y, (16, "dim", detail))
        y += 38
    y += 4
    for label, values in RESULTS:
        for j, value in enumerate(values):
            card.line(y, *([(16, "dim", label)] if j == 0 else []), (66, "fg", value))
            y += 22
        y += 8
    card.loss_curve(16, y, 328, 90)
    y += 122
    card.line(y, (16, "green", "$"))
    return card.svg(y + 20, (32, y))


if __name__ == "__main__":
    here = Path(__file__).parent
    for theme in THEMES:
        (here / f"card-{theme}.svg").write_text(desktop(theme), encoding="utf-8")
    # One phone card for both themes: if a <source> rule in README.md combines max-width with
    # prefers-color-scheme, GitHub drops the max-width part and shows the phone card on laptops.
    (here / "card-mobile.svg").write_text(mobile("dark"), encoding="utf-8")
