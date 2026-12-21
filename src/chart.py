"""Draw the chart of the README from the two summaries of the analysis.

uv run src/chart.py
"""
import json

from plan import EXTRA_MODEL, MODELS, ROOT, TONES

SUMMARY_PATHS = [ROOT / "data/results/summary.json", ROOT / "data/results/extra_summary.json"]
CHART_PATH = ROOT / "figures/tone_by_model.svg"

MODEL_NAMES = {
    "claude-fable-5-2": "Fable 5.2",
    "claude-opus-5-5": "Opus 5.5",
    "claude-sonnet-5-5": "Sonnet 5.5",
    "claude-haiku-5-5": "Haiku 5.5",
}
HIGHLIGHT = "hostile"

INK, GRAY, LIGHT, RED, DARK = "#14182b", "#5b6270", "#d9dce1", "#b91c1c", "#334155"
FONT = "'Segoe UI', Helvetica, Arial, sans-serif"

WIDTH, MARGIN = 1080, 40
LABEL_RIGHT, PLOT_LEFT, PLOT_RIGHT = 400, 440, 930
RANGE = 7  # Percentage points shown on each side of zero
ROW, GROUP_GAP, TOP = 42, 18, 30


def x_of(points: float) -> float:
    middle = (PLOT_LEFT + PLOT_RIGHT) / 2
    return middle + points * (PLOT_RIGHT - PLOT_LEFT) / (2 * RANGE)


def signed(value: float) -> str:
    rounded = round(value, 1)
    sign = "+" if rounded > 0 else "−" if rounded < 0 else ""
    return f"{sign}{abs(rounded):.1f}"


def text(x: float, y: float, content: str, size: int, fill: str = INK, weight: int = 400,
         anchor: str = "start") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{content}</text>')


def line(x1: float, y1: float, x2: float, y2: float, stroke: str, width: float,
         extra: str = "") -> str:
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{width}"{extra}/>')


def draw(by_model: dict) -> str:
    """Return the chart as SVG: one group of rows per model, one row per tone."""
    tones = [tone for tone in TONES if tone != "neutral"]
    group = len(tones) * ROW
    bottom = TOP + len(MODEL_NAMES) * group + (len(MODEL_NAMES) - 1) * GROUP_GAP
    height = bottom + 100
    parts = [f'<rect width="{WIDTH}" height="{height}" fill="#ffffff"/>']

    for points in (-5, 5):
        parts.append(line(x_of(points), TOP, x_of(points), bottom, LIGHT, 1.5, ' stroke-dasharray="3 5"'))
    parts.append(line(x_of(0), TOP - 6, x_of(0), bottom + 6, INK, 2))

    for g, (model, name) in enumerate(MODEL_NAMES.items()):
        top = TOP + g * (group + GROUP_GAP)
        if g:
            parts.append(line(MARGIN, top - GROUP_GAP / 2, WIDTH - MARGIN, top - GROUP_GAP / 2, LIGHT, 1.5))
        parts.append(text(MARGIN, top + 34, name, 30, weight=700))
        parts.append(text(MARGIN, top + 68, f"{by_model[model]['neutral']['mean']:.0f}% correct", 22, GRAY))
        parts.append(text(MARGIN, top + 96, "with the neutral tone", 22, GRAY))

        for r, tone in enumerate(tones):
            y = top + r * ROW + ROW / 2
            result = by_model[model][tone]
            color, weight = (RED, 700) if tone == HIGHLIGHT else (DARK, 400)
            label_color = RED if tone == HIGHLIGHT else INK
            parts.append(text(LABEL_RIGHT, y + 9, tone.capitalize(), 26, label_color, weight, "end"))
            parts.append(line(x_of(result["low"]), y, x_of(result["high"]), y, color, 5,
                              ' stroke-linecap="round"'))
            parts.append(f'<circle cx="{x_of(result["difference"]):.1f}" cy="{y:.1f}" r="8.5" '
                         f'fill="{color}" stroke="#ffffff" stroke-width="3"/>')
            parts.append(text(WIDTH - MARGIN, y + 10, signed(result["difference"]), 28, label_color,
                              max(weight, 600), "end"))

    for points, label in ((-5, "−5"), (0, "0"), (5, "+5")):
        parts.append(text(x_of(points), bottom + 36, label, 24, INK if points == 0 else GRAY,
                          700 if points == 0 else 400, "middle"))
    parts.append(text(x_of(0) - 34, bottom + 72, "← worse than neutral", 22, GRAY, anchor="end"))
    parts.append(text(x_of(0) + 34, bottom + 72, "better than neutral →", 22, GRAY))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" '
            f'aria-label="Accuracy difference between each tone and the neutral tone, per model, '
            f'with 95% intervals. Every interval includes zero.">{"".join(parts)}</svg>\n')


if __name__ == "__main__":
    by_model = {}
    for path in SUMMARY_PATHS:
        by_model.update(json.loads(path.read_text(encoding="utf-8"))["secondary"]["accuracy_by_model"])

    assert set(by_model) == {*MODELS, EXTRA_MODEL}
    CHART_PATH.parent.mkdir(parents=True, exist_ok=True)
    CHART_PATH.write_text(draw(by_model), encoding="utf-8")
    print(f"The chart is in {CHART_PATH}")
