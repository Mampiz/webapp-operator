#!/usr/bin/env python3
"""Draws architecture-light.svg and architecture-dark.svg.

One drawing and two palettes, because GitHub shows the README in both themes.
The logos are from Simple Icons (CC0).
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
THEMES = {
    "light": dict(bg="#ffffff", ink="#1f2328", soft="#59636e", card="#ffffff", line="#d1d9e0", zone="#f6f8fa",
                  ok="#1a7f37", no="#cf222e", accent="#7b42bc", warm="#bc4c00", k8s="#326ce5", k8szone="#eef4ff"),
    "dark": dict(bg="#0d1117", ink="#f0f6fc", soft="#9198a1", card="#151b23", line="#3d444d", zone="#10151c",
                 ok="#4ac26b", no="#ff7b72", accent="#b48aef", warm="#f0a35e", k8s="#79a7ff", k8szone="#111a2b"),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def draw(c):
    out = []

    def text(x, y, words, size=13, color="ink", weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c[color]}" '
                   f'text-anchor="{anchor}">{words}</text>')

    def rect(x, y, w, h, fill="card", stroke="line", dash="", radius=10, width=1.2):
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{c[fill]}" '
                   f'stroke="{c[stroke]}" stroke-width="{width}"{dashes}/>')

    def icon(name, x, y, size, color):
        path = re.search(r'<path d="([^"]+)"', (HERE / "icons" / f"{name}.svg").read_text()).group(1)
        out.append(f'<path transform="translate({x} {y}) scale({size / 24})" fill="{c[color]}" d="{path}"/>')

    def card(x, y, w, h, title, detail, logo=None, color="ink"):
        rect(x, y, w, h)
        left = x + 14
        if logo:
            icon(logo, x + 14, y + h / 2 - 11, 22, color)
            left = x + 48
        lines = detail if isinstance(detail, list) else [detail]
        top = y + h / 2 - 8 * len(lines) + 4
        text(left, top, title, 14, weight=600)
        for i, line in enumerate(lines):
            text(left, top + 18 + 16 * i, line, 12, "soft")

    def arrow(points, color, label=None, at=None, anchor="middle", dash=""):
        path = "M" + " L".join(f"{x} {y}" for x, y in points)
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<path d="{path}" fill="none" stroke="{c[color]}" stroke-width="2"{dashes} '
                   f'marker-end="url(#{color})"/>')
        if label:
            text(*at, label, 12, color, 600, anchor)


    def code(x, y, lines):
        for i, line in enumerate(lines):
            out.append(f'<text x="{x}" y="{y + 20 * i}" font-size="13" fill="{c["ink"]}" xml:space="preserve" '
                       f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{line}</text>')

    # What a person writes
    text(24, 100, "YOU WRITE", 11, "soft", 700)
    rect(24, 112, 220, 168, "zone")
    code(42, 142, ["kind: WebApp", "spec:", "  image: my-api:v1.2.3", "  port: 8080", "  autoscaling:",
                   "    minReplicas: 2", "    maxReplicas: 10"])

    rect(300, 24, 876, 420, "k8szone", "k8s", "", 12, 1.6)
    icon("kubernetes", 316, 36, 22, "k8s")
    text(348, 53, "Kubernetes", 14, "k8s", 700)
    arrow([(244, 210), (332, 210)], "accent", "apply", (274, 198))

    card(340, 168, 180, 84, "Admission", ["fills in defaults,", "refuses mutable tags"])
    arrow([(520, 210), (572, 210)], "accent")
    rect(580, 148, 210, 124, "card", "k8s", "", 10, 1.6)
    text(685, 184, "webapp-operator", 15, weight=700, anchor="middle")
    text(685, 208, "compares what you wrote", 12, "soft", anchor="middle")
    text(685, 224, "with what is running,", 12, "soft", anchor="middle")
    text(685, 240, "and fixes the difference", 12, "soft", anchor="middle")

    children = [("Deployment", "hardened pods, readiness"), ("Service", "one stable address"),
                ("Autoscaler", "only if you ask for it"), ("Disruption budget", "only if you ask for it")]
    for i, (title, detail) in enumerate(children):
        y = 76 + i * 72
        card(940, y, 216, 56, title, detail)
        arrow([(790, 210), (860, 210), (860, y + 28), (932, y + 28)], "ok")
    text(826, 198, "creates", 12, "ok", 600, "middle")

    # The way back
    arrow([(1048, 348), (1048, 400), (685, 400), (685, 280)], "warm", dash="5 4")
    text(866, 392, "somebody changes or deletes one: it is put back", 12, "warm", 600, "middle")
    arrow([(630, 148), (630, 104)], "k8s")
    text(630, 80, "status: Available, Progressing, Degraded", 12, "k8s", 600, "middle")

    markers = "".join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M0 0L10 5L0 10z" fill="{c[k]}"/></marker>' for k in ("accent", "ok", "warm", "k8s"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 468" font-family="{FONT}">'
            f'<defs>{markers}</defs><rect width="1200" height="468" fill="{c["bg"]}"/>' + "".join(out) + "</svg>\n")


for theme, colors in THEMES.items():
    (HERE / f"architecture-{theme}.svg").write_text(draw(colors))
