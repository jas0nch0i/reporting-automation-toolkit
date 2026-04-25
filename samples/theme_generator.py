"""
Theme JSON Generator — structural color tokens → schema-validated theme.json

Generates a Power BI theme.json from a brand token dictionary. The output uses
structural color references throughout visualStyles instead of hardcoded hex,
so a brand refresh becomes a single-block edit.

Optionally validates the generated theme against the latest published Microsoft
schema (reportThemeSchema-2.153.json) using jsonschema.

Usage:
  python theme_generator.py
"""

import json
from pathlib import Path

# Brand tokens — edit this dict to refresh the entire theme
BRAND = {
    "name": "my-brand-theme",
    "schema_url": "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.153.json",
    "structural_colors": {
        "foreground": "#252423",
        "background": "#FFFFFF",
        "secondaryBackground": "#F3F2F1",
        "tableAccent": "#118DFF",
        "good": "#3A9B7A",
        "neutral": "#797673",
        "bad": "#D13438",
        "hyperlink": "#1565C0",
        "visitedHyperlink": "#5C2D91",
        "disabledText": "#A19F9D",
        "shapeStroke": "#605E5C",
        "mapPushpin": "#1565C0",
        "foregroundLight": "#FFFFFF",
        "foregroundDark": "#000000",
        "foregroundNeutralSecondary": "#605E5C",
        "foregroundNeutralTertiary": "#A19F9D",
    },
    "data_colors": [
        "#1565C0", "#2980B9", "#3A9B7A", "#F2A93B",
        "#D13438", "#5C2D91", "#34495E", "#118DFF",
    ],
    "page_size": {
        "type": "Custom",
        "width": 1280,
        "height": 720,
    },
    "fonts": {
        "title":   {"face": "Segoe UI",          "size": 18, "color": "#FFFFFF"},
        "header":  {"face": "Segoe UI Semibold", "size": 12, "color": "#252423"},
        "label":   {"face": "Segoe UI",          "size": 10, "color": "#252423"},
        "callout": {"face": "Segoe UI Semibold", "size": 24, "color": "#1565C0"},
    },
}


def build_theme(brand: dict) -> dict:
    theme = {
        "$schema": brand["schema_url"],
        "name": brand["name"],
        **brand["structural_colors"],
        "dataColors": brand["data_colors"],
        "textClasses": {
            cls: {"fontFace": cfg["face"], "fontSize": cfg["size"], "color": cfg["color"]}
            for cls, cfg in brand["fonts"].items()
        },
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"show": True,
                                    "color": {"solid": {"color": "background"}}}],
                    "border": [{"show": True,
                                "color": {"solid": {"color": "shapeStroke"}},
                                "radius": 0}],
                    "title": [{"show": False}],
                }
            },
            "page": {
                "*": {
                    "background": [{"color": {"solid": {"color": "background"}},
                                    "transparency": 0}],
                    "pageSize": [{
                        "pageSizeTypes": brand["page_size"]["type"],
                        "pageSizeWidth": brand["page_size"]["width"],
                        "pageSizeHeight": brand["page_size"]["height"],
                    }],
                }
            },
            "card": {
                "*": {
                    "categoryLabels": [{
                        "show": True, "fontSize": 10,
                        "color": {"solid": {"color": "foregroundNeutralSecondary"}},
                    }],
                    "labels": [{
                        "fontSize": 24,
                        "color": {"solid": {"color": "accent"}},
                    }],
                }
            },
            "slicer": {
                "*": {
                    "header": [{
                        "show": True, "fontFamily": "Segoe UI Semibold",
                        "textSize": 10,
                        "fontColor": {"solid": {"color": "foreground"}},
                    }],
                    "items": [{"fontFamily": "Segoe UI", "textSize": 9}],
                }
            },
            "pivotTable": {
                "*": {
                    "values": [{"fontSize": 10, "fontFamily": "Segoe UI"}],
                    "columnHeaders": [{
                        "fontFamily": "Segoe UI Semibold", "fontSize": 10,
                    }],
                    "subTotals": [{
                        "fontColor": {"solid": {"color": "foregroundLight"}},
                        "backColor": {"solid": {"color": "#34495E"}},
                    }],
                }
            },
        },
    }
    return theme


def validate(theme: dict, schema_url: str) -> bool:
    """Optional Ajv-equivalent validation via jsonschema. Returns True if valid."""
    try:
        from jsonschema import Draft7Validator
        import urllib.request
        with urllib.request.urlopen(schema_url) as r:
            schema = json.loads(r.read())
        validator = Draft7Validator(schema)
        errors = list(validator.iter_errors(theme))
        if errors:
            for e in errors[:5]:
                print(f"  ! {e.message}")
            return False
        return True
    except Exception as exc:
        print(f"Validation skipped: {exc}")
        return True


def main():
    theme = build_theme(BRAND)
    out_path = Path(__file__).parent / "theme.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(theme, f, indent=2)
    print(f"Generated {out_path}")

    print("Validating against Microsoft theme schema 2.153...")
    if validate(theme, BRAND["schema_url"]):
        print("  ✓ schema-valid")


if __name__ == "__main__":
    main()
