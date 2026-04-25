# Reporting Automation Toolkit

<p align="left">
  <img src="https://img.shields.io/badge/Power%20BI-PBIP%20%2F%20TMDL-blue" />
  <img src="https://img.shields.io/badge/Python-Automation-blue" />
  <img src="https://img.shields.io/badge/Git-Version%20Control-blue" />
  <img src="https://img.shields.io/badge/AI-Assisted-blue" />
  <img src="https://img.shields.io/badge/JSON%20Schema-Validated-blue" />
</p>

Reusable automation patterns for Power BI deployment, measure generation, theming, and semantic-model documentation. Built around the modern PBIP / TMDL / PBIR file format so reports become version-controlled, scriptable, and CI-ready.

---

> [!IMPORTANT]
> This toolkit demonstrates patterns and reference implementations. Where business datasets would normally be used, the examples here use synthetic or public reference data so the structure, logic, and value are clear without exposing client work.

## Why this toolkit exists

Power BI report development carries a lot of repeatable but manual overhead:
- Authoring 20+ measures by hand, one at a time, in Desktop
- Pasting brand colors and font sizes into every visual
- Documenting the model after the fact (or never)
- Close-and-reopen cycles to deploy a single visual change
- Brand refreshes that touch every visual file

Each of these has a script, template, or schema-validated alternative. This toolkit collects the patterns into a single, reusable reference.

---

## What it covers

| Module | Purpose |
|---|---|
| **Deployment workflow** | PBIP project structure + Git workflow + Power BI Service deployment via Fabric APIs |
| **Measure batch generator** | CSV / YAML measure spec → TMDL file emitting valid DAX, descriptions, format strings, and display folders |
| **Theme JSON generator** | Schema-validated `theme.json` with structural color tokens, `textClasses`, wildcard selectors, and `pageSize` block |
| **Semantic-model auto-documentation** | TMDL parser → Markdown data dictionary with Mermaid ER diagram, measure reference, and Power Query source analysis |

---

## Module 1 — Deployment workflow

Modern Power BI reports stored as PBIP projects can be version-controlled in Git, branched per feature, and deployed via the Fabric Git Integration. This module shows the end-to-end pattern.

**Pattern**

```
[Power BI Desktop]
  ↓ save as PBIP (Enhanced Report Format)
[Local Git working tree]
  ↓ branch + commit
[GitHub repository]
  ↓ pull request + review
[Fabric workspace via Git Integration]
  ↓ scheduled refresh + sharing
[Stakeholders / executive audience]
```

![Deployment pipeline](images/01-deployment-pipeline.png)

**What this gives you**
- Diff-friendly source control (TMDL is text)
- Code review on dashboard changes (PR-based)
- Rollback by Git revert
- CI hooks for theme validation, schema checks, audit gates

---

## Module 2 — Measure batch generator

Hand-authoring 20+ DAX measures in Desktop is slow, error-prone, and produces inconsistent metadata. This module reads a measure spec from CSV or YAML and emits a TMDL file with full descriptions, format strings, and display folders pre-populated.

**Input** — `measures.csv`

| name | dax | format | folder | description |
|---|---|---|---|---|
| Total Revenue | SUM(Sales[Amount]) | "$#,0" | Revenue | Sum of all sale amounts |
| Revenue YoY % | DIVIDE([Total Revenue]-[Revenue PY],[Revenue PY]) | "0.0%" | Revenue | Year-over-year revenue growth |
| Active Customers | DISTINCTCOUNT(Sales[CustomerID]) | "#,0" | Customers | Distinct customers with purchases |

**Output** — TMDL block

```tmdl
measure 'Total Revenue' = SUM(Sales[Amount])
    formatString: "$#,0"
    displayFolder: Revenue
    description: Sum of all sale amounts

measure 'Revenue YoY %' = DIVIDE([Total Revenue]-[Revenue PY],[Revenue PY])
    formatString: "0.0%"
    displayFolder: Revenue
    description: Year-over-year revenue growth
```

![Measure generation flow](images/02-measure-generation-flow.png)

**AI-assisted enhancement**
- Optional LLM call to draft business-friendly descriptions when the spec only contains DAX
- Optional LLM call to suggest measure names for consistency (e.g., "Total X" / "Avg Y" / "% Z" prefixes)

---

## Module 3 — Theme JSON generator

Theme files using hardcoded hex colors create maintenance debt. A brand refresh touches every visual. This module generates a `theme.json` using **structural colors** — `accent`, `foreground`, `background`, `good`, `neutral`, `bad`, `tableAccent` — that propagate through `visualStyles` via wildcard `*` selectors.

**Pattern**

- `$schema` reference to the latest Microsoft theme schema (autocomplete + Ajv validation in editor)
- Structural color tokens at the theme root
- `dataColors` array with brand palette
- `textClasses` (`title`, `header`, `label`, `callout`) for typography tokens
- Wildcard `visualStyles.*.* ` for cross-visual defaults
- Named overrides for `card`, `slicer`, `pivotTable`, `lineChart`, `columnChart`, `barChart`, `donutChart`
- `pageSize` block for canvas dimension control

**Brand refresh impact**

Before: edit every visual.json file manually (~30 visuals × ~2 min each = ~1 hour)
After: edit one `theme.json` block, regenerate, push (~5 minutes)

![Theme before / after](images/04-theme-before-after.png)

**Validation**

```python
from jsonschema import validate
import json, urllib.request

schema_url = "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.153.json"
with urllib.request.urlopen(schema_url) as r:
    schema = json.loads(r.read())

with open("theme.json") as f:
    theme = json.load(f)

validate(theme, schema)  # raises if invalid
```

The same Ajv schema Power BI Desktop uses on import. Errors surface before deployment instead of at theme-import time.

---

## Module 4 — Semantic-model auto-documentation

Stakeholders ask "what does this measure do?" and "where does this data come from?" — and the answer usually lives in someone's head. This module reads TMDL files and emits a Markdown data dictionary covering:

1. **Model overview** — schema type, table counts, relationships, refresh mode
2. **Mermaid ER diagram** — auto-rendered in GitHub
3. **Relationship summary** — From / To / Direction / Active
4. **Data dictionary** — every column with data type and description
5. **Measure reference** — every measure with full DAX, format, folder, business-language description
6. **Data sources** — Power Query M analysis: source connections, transformation steps, type mappings
7. **Report pages** — visual inventory per page

![Documentation pipeline](images/03-doc-auto-pipeline.png)

**Generated output sample (excerpt)**

```markdown
## Measure Reference — Revenue folder

### [Total Revenue]
**Format:** `$#,0` · **Folder:** Revenue

```dax
SUM(Sales[Amount])
```

Sum of all sale amounts across the active filter context.

### [Revenue YoY %]
**Format:** `0.0%` · **Folder:** Revenue

```dax
DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY])
```

Year-over-year revenue growth as a percentage of prior year.
```

---

## Pilot results — framework targets

Validated on internal pilot builds. Treat as design intent; capture your own baseline before applying.

| Metric | Before | After |
|---|---|---|
| Close-reopen cycles per build | 6+ | 2–3 |
| Measure authoring throughput (15+ measures) | ~1.5 hrs | ~20 min |
| Brand refresh on 30-visual report | ~2 hrs | ~5 min |
| Semantic-model documentation effort | half day, manual | <5 min, automated |
| Manual formatting per build | dozens of Desktop steps | near zero (theme-driven) |

---

## Tech stack

- **Python** — pandas, Jinja2, jsonschema, PyYAML
- **TMDL** — Tabular Model Definition Language (Microsoft)
- **PBIP / PBIR** — Enhanced Report Format
- **JSON Schema** — Ajv-compatible validation against published Microsoft schemas
- **Git / GitHub Actions** — version control + CI hooks
- **Power BI Desktop** — authoring surface
- **Optional LLM** — measure description drafting, naming suggestions

---

## Repository layout

```
reporting-automation-toolkit/
├── README.md
├── images/
│   ├── 01-deployment-pipeline.png
│   ├── 02-measure-generation-flow.png
│   ├── 03-doc-auto-pipeline.png
│   └── 04-theme-before-after.png
└── samples/
    ├── measures.csv                     # sample measure spec
    ├── theme.json                       # generated example
    ├── measure_generator.py             # CSV → TMDL
    ├── theme_generator.py               # tokens → schema-validated theme
    └── tmdl_doc_generator.py            # TMDL → Markdown
```

---

## Connect

- 🔗 [LinkedIn](https://www.linkedin.com/in/jas0n-ch0i/)
- 📧 [Email me](mailto:jchoi815@gmail.com)
