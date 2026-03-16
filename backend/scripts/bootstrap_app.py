from __future__ import annotations

import argparse

from app.core.config import settings
from app.db.session import SessionLocal, create_db_and_tables
from app.services.admin_bootstrap import bootstrap_application


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap the Smart Retail application database.")
    parser.add_argument("--reset-catalog", action="store_true", help="Delete and reseed products.")
    parser.add_argument("--reset-registry", action="store_true", help="Delete and recreate model registry records.")
    args = parser.parse_args()

    create_db_and_tables()
    with SessionLocal() as db:
        result = bootstrap_application(
            db=db,
            settings=settings,
            reset_catalog=args.reset_catalog,
            reset_registry=args.reset_registry,
        )

    print(
        "Bootstrap completed:",
        f"run_id={result['run_id']}",
        f"status={result['status']}",
        f"catalog_inserted={result['catalog_inserted']}",
        f"catalog_updated={result['catalog_updated']}",
        f"total_products={result['total_products']}",
        f"models_created={result['models_created']}",
        f"models_updated={result['models_updated']}",
    )


if __name__ == "__main__":
    main()
