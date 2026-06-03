from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_report(
    output_dir: str | Path,
    *,
    config: dict[str, Any],
    train_meta: dict[str, Any],
    metrics: dict[str, Any],
    importance: list[dict[str, Any]],
) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    payload = {
        "config": config,
        "train": train_meta,
        "metrics": metrics,
        "feature_importance_top": importance[:30],
    }

    json_path = out / "pipeline_report.json"
    md_path = out / "pipeline_report.md"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Pipeline Report",
        "",
        "## Model",
        "",
        f"- type: `{train_meta.get('model_type')}`",
        f"- best_iteration: `{train_meta.get('best_iteration', '')}`",
        "",
        "## Metrics",
        "",
    ]
    for key, value in metrics.items():
        lines.append(f"- {key}: `{value}`")

    lines.extend(["", "## Feature Importance Top", ""])
    for row in importance[:10]:
        lines.append(f"- {row['feature']}: `{row['importance']}`")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, md_path
