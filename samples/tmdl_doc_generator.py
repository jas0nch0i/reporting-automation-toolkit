"""
TMDL → Markdown documentation generator

Reads TMDL files from a Power BI semantic model folder and emits a Markdown
data dictionary covering tables, columns, measures, relationships, and a
Mermaid ER diagram that renders directly in GitHub.

This is a simplified reference implementation. A production version would
parse all PBIR sub-formats and incorporate Power Query M analysis from
partition definitions.

Usage:
  python tmdl_doc_generator.py <semantic_model_path> > MODEL.md
"""

import re
import sys
from pathlib import Path
from collections import defaultdict


HEADER = """# Semantic Model Documentation

**Generated:** auto-generated from TMDL · do not edit by hand

---

## Model Overview

| Property | Value |
|---|---|
| Tables | {table_count} |
| Measures | {measure_count} |
| Relationships | {relationship_count} |

---

"""


def parse_tmdl(folder: Path) -> dict:
    """Very simple TMDL parser — sufficient for demo/portfolio purposes."""
    tables = {}
    measures_by_table = defaultdict(list)
    relationships = []

    for tmdl_file in folder.rglob("*.tmdl"):
        text = tmdl_file.read_text(encoding="utf-8", errors="ignore")

        # Tables
        table_match = re.search(r"^table\s+(\S+)", text, re.MULTILINE)
        if table_match:
            table_name = table_match.group(1).strip("'\"")
            tables.setdefault(table_name, {"columns": [], "description": ""})

            # Columns
            for col_match in re.finditer(
                r"^\s*column\s+(\S+)\s*\n\s*dataType:\s*(\w+)",
                text, re.MULTILINE
            ):
                col_name = col_match.group(1).strip("'\"")
                col_type = col_match.group(2)
                tables[table_name]["columns"].append({
                    "name": col_name, "type": col_type,
                })

            # Measures
            for m_match in re.finditer(
                r"^\s*measure\s+'?([^'\n=]+)'?\s*=\s*(.+?)(?=^\s*measure|\Z)",
                text, re.MULTILINE | re.DOTALL
            ):
                measures_by_table[table_name].append({
                    "name": m_match.group(1).strip(),
                    "dax": m_match.group(2).strip()[:200],
                })

        # Relationships
        for rel in re.finditer(
            r"relationship\s+\S+\s*\n.*?fromTable:\s*(\S+).*?fromColumn:\s*(\S+).*?toTable:\s*(\S+).*?toColumn:\s*(\S+)",
            text, re.DOTALL,
        ):
            relationships.append({
                "from_table": rel.group(1),
                "from_column": rel.group(2),
                "to_table": rel.group(3),
                "to_column": rel.group(4),
            })

    return {
        "tables": tables,
        "measures": dict(measures_by_table),
        "relationships": relationships,
    }


def emit_mermaid(model: dict) -> str:
    lines = ["## Data Model Diagram", "", "```mermaid", "erDiagram"]
    for tbl, info in model["tables"].items():
        lines.append(f"    {tbl} {{")
        for col in info["columns"][:6]:
            lines.append(f"        {col['type']} {col['name']}")
        if len(info["columns"]) > 6:
            lines.append(f"        ... {len(info['columns']) - 6}_more_columns")
        lines.append(f"    }}")
    for rel in model["relationships"]:
        lines.append(f"    {rel['to_table']} ||--o{{ {rel['from_table']} : \"{rel['from_column']}\"")
    lines.extend(["```", "", "---", ""])
    return "\n".join(lines)


def emit_data_dictionary(model: dict) -> str:
    lines = ["## Data Dictionary", ""]
    for tbl, info in model["tables"].items():
        lines.append(f"### {tbl}")
        lines.append("")
        lines.append("| Column | Type |")
        lines.append("|---|---|")
        for col in info["columns"]:
            lines.append(f"| {col['name']} | {col['type']} |")
        lines.append("")
    lines.append("---")
    lines.append("")
    return "\n".join(lines)


def emit_measures(model: dict) -> str:
    lines = ["## Measure Reference", ""]
    for tbl, measures in model["measures"].items():
        if not measures:
            continue
        lines.append(f"### {tbl}")
        lines.append("")
        for m in measures:
            lines.append(f"#### `{m['name']}`")
            lines.append("```dax")
            lines.append(m["dax"])
            lines.append("```")
            lines.append("")
    lines.append("---")
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python tmdl_doc_generator.py <semantic_model_path>",
              file=sys.stderr)
        sys.exit(1)

    folder = Path(sys.argv[1])
    if not folder.is_dir():
        print(f"Not a directory: {folder}", file=sys.stderr)
        sys.exit(1)

    model = parse_tmdl(folder)
    table_count = len(model["tables"])
    measure_count = sum(len(v) for v in model["measures"].values())
    rel_count = len(model["relationships"])

    print(HEADER.format(table_count=table_count,
                        measure_count=measure_count,
                        relationship_count=rel_count))
    print(emit_mermaid(model))
    print(emit_data_dictionary(model))
    print(emit_measures(model))


if __name__ == "__main__":
    main()
