"""
Generate workflow diagrams for the Reporting Automation Toolkit.

Outputs (saved to ../images/):
  01-deployment-pipeline.png   — PBIP/Git/Fabric deployment workflow
  02-measure-generation-flow.png — CSV → TMDL measure batch generator
  03-doc-auto-pipeline.png     — TMDL → Markdown documentation
  04-theme-before-after.png    — structural-color theme refresh impact
"""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "images"
IMG_DIR.mkdir(exist_ok=True, parents=True)

# Brand palette
PRIMARY = "#1565C0"
SECONDARY = "#2980B9"
GOOD = "#3A9B7A"
ACCENT = "#F2A93B"
NEUTRAL = "#605E5C"
LIGHT = "#F3F2F1"
WHITE = "#FFFFFF"

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 130,
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
})


def draw_box(ax, x, y, w, h, text, fill=PRIMARY, fontcolor=WHITE,
             fontsize=10, weight="bold", subtitle=None):
    """Draw a rounded box with centered text."""
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.02,rounding_size=0.08",
                         linewidth=1.2,
                         facecolor=fill, edgecolor=fill)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2 + (0.08 if subtitle else 0),
            text, ha="center", va="center",
            color=fontcolor, fontsize=fontsize, fontweight=weight)
    if subtitle:
        ax.text(x + w / 2, y + h / 2 - 0.18,
                subtitle, ha="center", va="center",
                color=fontcolor, fontsize=fontsize - 2, alpha=0.9)


def draw_arrow(ax, x1, y1, x2, y2, color=NEUTRAL, lw=2):
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle="->,head_width=0.20,head_length=0.30",
                            color=color, linewidth=lw, mutation_scale=12,
                            zorder=10)
    ax.add_patch(arrow)


# ---------------------------------------------------------------------------
# Diagram 1 — Deployment pipeline
# ---------------------------------------------------------------------------
def deployment_pipeline():
    fig, ax = plt.subplots(figsize=(13, 4.5))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 4.5)
    ax.set_aspect("equal")
    ax.axis("off")

    stages = [
        (0.4,  1.3, "Power BI\nDesktop", "save as PBIP",       PRIMARY),
        (3.0,  1.3, "Local Git\nworking tree", "branch + commit", SECONDARY),
        (5.6,  1.3, "GitHub\nrepository", "PR + review",        GOOD),
        (8.2,  1.3, "Fabric\nworkspace", "Git Integration",     ACCENT),
        (10.8, 1.3, "Stakeholders", "scheduled refresh",       NEUTRAL),
    ]
    box_w, box_h = 1.9, 1.6
    for (x, y, title, subtitle, color) in stages:
        draw_box(ax, x, y, box_w, box_h, title, fill=color, subtitle=subtitle, fontsize=10)

    # Arrows between stages
    for i in range(len(stages) - 1):
        x1 = stages[i][0] + box_w
        x2 = stages[i + 1][0]
        y = stages[i][1] + box_h / 2
        draw_arrow(ax, x1 + 0.05, y, x2 - 0.05, y)

    # CI hooks annotation
    ax.text(6.5, 3.7,
            "CI hooks (GitHub Actions): theme JSON validation · TMDL syntax check · audit gate",
            ha="center", fontsize=9, color=NEUTRAL, style="italic")

    ax.set_title("PBIP Deployment Pipeline — Desktop → Git → Fabric → Stakeholders",
                 fontsize=13, fontweight="bold", pad=16)
    fig.tight_layout()
    out = IMG_DIR / "01-deployment-pipeline.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  saved {out.name}")


# ---------------------------------------------------------------------------
# Diagram 2 — Measure generation flow
# ---------------------------------------------------------------------------
def measure_generation_flow():
    fig, ax = plt.subplots(figsize=(13, 5.6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 5.6)
    ax.set_aspect("equal")
    ax.axis("off")

    # Top row — input sources
    draw_box(ax, 0.5, 4.0, 2.8, 1.0, "measures.csv",
             fill=LIGHT, fontcolor=NEUTRAL, fontsize=11, weight="bold",
             subtitle="name · DAX · format · folder · description")

    draw_box(ax, 4.0, 4.0, 2.8, 1.0, "measures.yaml",
             fill=LIGHT, fontcolor=NEUTRAL, fontsize=11, weight="bold",
             subtitle="alternate spec format")

    # Convergence to Python script
    draw_box(ax, 5.0, 2.4, 3.0, 1.0, "measure_generator.py",
             fill=PRIMARY, subtitle="pandas + Jinja2 template")

    # Optional AI assist
    draw_box(ax, 9.0, 2.4, 3.5, 1.0, "AI assist (optional)",
             fill=ACCENT, subtitle="LLM drafts descriptions / names")

    # Output
    draw_box(ax, 5.0, 0.7, 3.0, 1.0, "_Measures.tmdl",
             fill=GOOD, subtitle="valid TMDL · descriptions · folders")

    # Arrows
    draw_arrow(ax, 1.9, 4.0, 6.0, 3.4)
    draw_arrow(ax, 5.4, 4.0, 6.5, 3.4)
    draw_arrow(ax, 6.5, 2.4, 6.5, 1.7)
    draw_arrow(ax, 9.0, 2.9, 8.0, 2.9, color=ACCENT)

    # Validation note
    ax.text(6.5, 0.2,
            "Imported into Power BI Desktop or pushed via TMDL Web · all measures validate before deploy",
            ha="center", fontsize=9, color=NEUTRAL, style="italic")

    ax.set_title("Measure Batch Generator — CSV / YAML → Validated TMDL",
                 fontsize=13, fontweight="bold", pad=16)
    fig.tight_layout()
    out = IMG_DIR / "02-measure-generation-flow.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  saved {out.name}")


# ---------------------------------------------------------------------------
# Diagram 3 — Doc auto-pipeline
# ---------------------------------------------------------------------------
def doc_auto_pipeline():
    fig, ax = plt.subplots(figsize=(13, 5.6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 5.6)
    ax.set_aspect("equal")
    ax.axis("off")

    # Inputs — left side
    inputs = [
        (0.4, 4.3, "TMDL files",        "tables · columns · measures"),
        (0.4, 3.1, "relationships.tmdl", "fact ↔ dimension joins"),
        (0.4, 1.9, "Power Query M",      "data sources · transforms"),
        (0.4, 0.7, "visual.json",        "report pages · visuals"),
    ]
    for (x, y, title, sub) in inputs:
        draw_box(ax, x, y, 3.2, 0.95, title,
                 fill=LIGHT, fontcolor=NEUTRAL, fontsize=10, subtitle=sub)

    # Center processor
    draw_box(ax, 5.4, 2.4, 2.8, 1.0,
             "tmdl_doc_generator.py",
             fill=PRIMARY, subtitle="parser · template · Mermaid")

    # Outputs — right side
    outputs = [
        (9.4, 4.3, "Model overview",        "tables · refresh · counts"),
        (9.4, 3.1, "Mermaid ER diagram",    "renders in GitHub"),
        (9.4, 1.9, "Data dictionary",       "every column documented"),
        (9.4, 0.7, "Measure reference",     "DAX + business descriptions"),
    ]
    for (x, y, title, sub) in outputs:
        draw_box(ax, x, y, 3.2, 0.95, title,
                 fill=GOOD, subtitle=sub)

    # Arrows from inputs to processor
    for (x, y, _, _) in inputs:
        draw_arrow(ax, x + 3.2, y + 0.45, 5.4, 2.9)

    # Arrows from processor to outputs
    for (x, y, _, _) in outputs:
        draw_arrow(ax, 8.2, 2.9, x, y + 0.45)

    ax.set_title("Semantic-Model Auto-Documentation — TMDL → Markdown + Mermaid",
                 fontsize=13, fontweight="bold", pad=14)
    fig.tight_layout()
    out = IMG_DIR / "03-doc-auto-pipeline.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  saved {out.name}")


# ---------------------------------------------------------------------------
# Diagram 4 — Theme before / after (token-driven brand refresh)
# ---------------------------------------------------------------------------
def theme_before_after():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

    BEFORE = {
        "title": "BEFORE — Hardcoded hex colors",
        "tagline": "Brand refresh = edit every visual.json (~30 files, ~2 hours)",
        "swatches": [
            ("Card 1", "#1565C0"),
            ("Card 2", "#1666C1"),
            ("Header", "#1565C0"),
            ("Border 1", "#999999"),
            ("Border 2", "#A0A0A0"),
            ("KPI good", "#3A9B7A"),
            ("KPI good", "#3B9B7B"),
            ("Bar 1", "#1565C0"),
            ("Bar 2", "#1565C0"),
            ("Title", "#252423"),
            ("Subtitle", "#262524"),
            ("Body", "#252423"),
        ],
        "color": "#D13438",
    }

    AFTER = {
        "title": "AFTER — Structural color tokens",
        "tagline": "Brand refresh = edit one theme.json block (~5 minutes)",
        "swatches": [
            ("accent",              "#1565C0"),
            ("foreground",          "#252423"),
            ("background",          "#FFFFFF"),
            ("secondaryBackground", "#F3F2F1"),
            ("good",                "#3A9B7A"),
            ("neutral",             "#605E5C"),
            ("bad",                 "#D13438"),
            ("tableAccent",         "#118DFF"),
            ("hyperlink",           "#1565C0"),
            ("disabledText",        "#A19F9D"),
            ("shapeStroke",         "#605E5C"),
            ("foregroundLight",     "#FFFFFF"),
        ],
        "color": GOOD,
    }

    for ax, side in zip(axes, [BEFORE, AFTER]):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect("auto")
        ax.axis("off")
        ax.set_title(side["title"], fontsize=13, fontweight="bold",
                     color=side["color"], pad=10)
        ax.text(0.5, 0.96, side["tagline"], ha="center",
                fontsize=10, color=NEUTRAL, style="italic")

        # 4 cols × 3 rows of swatches
        for i, (label, color) in enumerate(side["swatches"]):
            row = i // 4
            col = i % 4
            x = 0.05 + col * 0.235
            y = 0.78 - row * 0.22
            box = FancyBboxPatch((x, y - 0.16), 0.22, 0.16,
                                 boxstyle="round,pad=0.005,rounding_size=0.02",
                                 facecolor=color, edgecolor=NEUTRAL, linewidth=0.5)
            ax.add_patch(box)
            text_color = "white" if color in [
                "#1565C0", "#1666C1", "#252423", "#262524", "#605E5C",
                "#D13438", "#3A9B7A", "#3B9B7B"
            ] else "#252423"
            ax.text(x + 0.11, y - 0.08, label, ha="center", va="center",
                    fontsize=8, color=text_color, fontweight="bold")
            ax.text(x + 0.11, y - 0.135, color, ha="center", va="center",
                    fontsize=7, color=text_color, family="monospace")

    fig.suptitle("Theme JSON Refactor — Hardcoded Hex → Structural Color Tokens",
                 fontsize=14, fontweight="bold", y=1.00)
    fig.tight_layout()
    out = IMG_DIR / "04-theme-before-after.png"
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  saved {out.name}")


def main():
    print("Generating workflow diagrams...")
    deployment_pipeline()
    measure_generation_flow()
    doc_auto_pipeline()
    theme_before_after()
    print(f"\nAll diagrams saved to {IMG_DIR}")


if __name__ == "__main__":
    main()
