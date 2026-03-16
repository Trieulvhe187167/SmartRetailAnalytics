from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models.model_registry import ModelRegistry
from app.models.pipeline_run import PipelineRun
from app.services.catalog_seed import seed_products


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _read_business_insights(path: Path | None, max_lines: int = 3) -> str | None:
    if path is None or not path.exists():
        return None
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        lines = []
        for row in reader:
            insight = (row.get("business_insight") or "").strip()
            if insight:
                lines.append(insight)
            if len(lines) >= max_lines:
                break
    return "\n".join(lines) if lines else None


def create_pipeline_run(db: Session, run_type: str, source_file: str | None = None) -> PipelineRun:
    run = PipelineRun(
        run_type=run_type,
        status="running",
        source_file=source_file,
        started_at=_utcnow(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def finalize_pipeline_run(db: Session, run: PipelineRun, status: str, log_lines: list[str]) -> PipelineRun:
    run.status = status
    run.finished_at = _utcnow()
    run.log_text = "\n".join(log_lines)
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def register_model_artifacts(db: Session, settings: Settings, reset: bool = False) -> dict[str, int]:
    if reset:
        db.execute(delete(ModelRegistry))
        db.commit()

    artifact_path = settings.best_model_path
    metrics_path = settings.model_metrics_path
    notes = _read_business_insights(settings.business_insights_path)

    if artifact_path is None or not artifact_path.exists():
        return {"created": 0, "updated": 0}

    trained_at = datetime.fromtimestamp(artifact_path.stat().st_mtime, tz=timezone.utc)
    version = trained_at.strftime("bootstrap-%Y%m%d-%H%M%S")
    artifact_key = str(artifact_path)
    metrics_key = str(metrics_path) if metrics_path else None

    existing = db.execute(select(ModelRegistry).where(ModelRegistry.model_name == "churn_classifier")).scalars().first()
    if existing is None:
        db.add(
            ModelRegistry(
                model_name="churn_classifier",
                version=version,
                artifact_path=artifact_key,
                metrics_path=metrics_key,
                trained_at=trained_at,
                notes=notes,
            )
        )
        db.commit()
        return {"created": 1, "updated": 0}

    existing.version = version
    existing.artifact_path = artifact_key
    existing.metrics_path = metrics_key
    existing.trained_at = trained_at
    existing.notes = notes
    db.add(existing)
    db.commit()
    return {"created": 0, "updated": 1}


def bootstrap_application(db: Session, settings: Settings, reset_catalog: bool = False, reset_registry: bool = False) -> dict:
    run = create_pipeline_run(db, run_type="app_bootstrap", source_file=str(settings.clean_transactions_path))
    log_lines = ["Bootstrap started."]
    try:
        catalog_result = seed_products(db=db, csv_path=settings.clean_transactions_path, reset=reset_catalog)
        log_lines.append(
            f"Catalog seeded: inserted={catalog_result['inserted']}, updated={catalog_result['updated']}, total={catalog_result['total_products']}."
        )

        registry_result = register_model_artifacts(db=db, settings=settings, reset=reset_registry)
        log_lines.append(
            f"Model registry synced: created={registry_result['created']}, updated={registry_result['updated']}."
        )

        finalize_pipeline_run(db, run, status="completed", log_lines=log_lines)
        return {
            "run_id": run.id,
            "status": "completed",
            "catalog_inserted": catalog_result["inserted"],
            "catalog_updated": catalog_result["updated"],
            "total_products": catalog_result["total_products"],
            "models_created": registry_result["created"],
            "models_updated": registry_result["updated"],
            "log_lines": log_lines,
        }
    except Exception as exc:
        log_lines.append(f"Bootstrap failed: {exc}")
        finalize_pipeline_run(db, run, status="failed", log_lines=log_lines)
        raise
