from __future__ import annotations

import argparse

from app.core.config import settings
from app.db.session import SessionLocal, create_db_and_tables
from app.services.catalog_seed import seed_products


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the product catalog from clean transactions.")
    parser.add_argument("--reset", action="store_true", help="Delete existing products before seeding.")
    args = parser.parse_args()

    create_db_and_tables()
    with SessionLocal() as db:
        result = seed_products(db=db, csv_path=settings.clean_transactions_path, reset=args.reset)

    print(
        "Catalog seed completed:",
        f"inserted={result['inserted']}",
        f"updated={result['updated']}",
        f"total_products={result['total_products']}",
    )


if __name__ == "__main__":
    main()
