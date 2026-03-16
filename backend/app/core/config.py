from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Smart Retail Analytics API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./app_data/smartretail.db"
    repo_root: Path = Field(default_factory=lambda: Path(__file__).resolve().parents[3])
    clean_transactions_path: Path | None = None
    customer_model_data_path: Path | None = None
    rules_global_path: Path | None = None
    rules_by_country_dir: Path | None = None
    cluster_summary_path: Path | None = None
    cluster_profile_path: Path | None = None
    customers_with_cluster_path: Path | None = None
    top_products_by_cluster_path: Path | None = None
    top_products_by_country_cluster_path: Path | None = None
    best_model_path: Path | None = None
    model_metrics_path: Path | None = None
    business_insights_path: Path | None = None
    model_config = SettingsConfigDict(env_file=".env", env_prefix="SMARTRETAIL_", extra="ignore")

    def model_post_init(self, __context) -> None:
        if self.clean_transactions_path is None:
            self.clean_transactions_path = self.repo_root / "data_clean" / "clean_transactions.csv"
        if self.customer_model_data_path is None:
            self.customer_model_data_path = self.repo_root / "data_clean" / "customer_model_data.csv"
        if self.rules_global_path is None:
            self.rules_global_path = self.repo_root / "output_rules" / "rules_global.csv"
        if self.rules_by_country_dir is None:
            self.rules_by_country_dir = self.repo_root / "output_rules" / "rules_by_country"
        if self.cluster_summary_path is None:
            self.cluster_summary_path = self.repo_root / "output_segmentation" / "cluster_summary_named.csv"
        if self.cluster_profile_path is None:
            self.cluster_profile_path = self.repo_root / "output_segmentation" / "cluster_profile.csv"
        if self.customers_with_cluster_path is None:
            self.customers_with_cluster_path = self.repo_root / "output_segmentation" / "customers_with_cluster.csv"
        if self.top_products_by_cluster_path is None:
            self.top_products_by_cluster_path = self.repo_root / "output_segmentation" / "top_products_by_cluster.csv"
        if self.top_products_by_country_cluster_path is None:
            self.top_products_by_country_cluster_path = self.repo_root / "output_segmentation" / "top_products_by_country_cluster.csv"
        if self.best_model_path is None:
            self.best_model_path = self.repo_root / "output_modeling" / "best_model.pkl"
        if self.model_metrics_path is None:
            self.model_metrics_path = self.repo_root / "output_modeling" / "model_metrics.csv"
        if self.business_insights_path is None:
            self.business_insights_path = self.repo_root / "output_modeling" / "business_insights.csv"


settings = Settings()
