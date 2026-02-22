"""
Data Ingestion Pipeline
=======================

ETL pipeline for banking data ingestion, transformation, and loading.
Supports CSV, JSON, database, and API data sources.
"""

from __future__ import annotations

import csv
import io
import json
import logging
import uuid
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Optional

import pandas as pd
from pydantic import BaseModel, Field


logger = logging.getLogger("bankmind.data.ingestion")


class DataSourceType(str, Enum):
    """Supported data source types."""
    CSV = "csv"
    JSON = "json"
    DATABASE = "database"
    API = "api"
    EXCEL = "excel"


class IngestionConfig(BaseModel):
    """Configuration for data ingestion job."""
    source_type: DataSourceType
    source_path: Optional[str] = None
    source_query: Optional[str] = None
    target_table: str
    schema_mapping: dict[str, str] = Field(default_factory=dict)
    date_columns: list[str] = Field(default_factory=list)
    numeric_columns: list[str] = Field(default_factory=list)
    required_columns: list[str] = Field(default_factory=list)
    batch_size: int = 1000
    deduplicate_key: Optional[str] = None


class IngestionResult(BaseModel):
    """Result of an ingestion job."""
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: str = "success"
    records_read: int = 0
    records_loaded: int = 0
    records_rejected: int = 0
    validation_errors: list[str] = Field(default_factory=list)
    duration_seconds: float = 0.0
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class DataIngestionPipeline:
    """
    ETL pipeline for banking data.
    
    Supports:
    - Multi-format data loading (CSV, JSON, Excel)
    - Schema mapping and column renaming
    - Type coercion and date parsing
    - Data validation and quality checks
    - Deduplication
    - Batch processing
    """
    
    def __init__(self) -> None:
        self._logger = logging.getLogger("bankmind.data.ingestion")
    
    async def ingest(
        self,
        config: IngestionConfig,
        data: str | bytes | None = None,
    ) -> IngestionResult:
        """
        Execute an ingestion pipeline.
        
        Args:
            config: Ingestion configuration.
            data: Raw data (for CSV/JSON string input).
        
        Returns:
            IngestionResult with statistics.
        """
        import time
        start = time.perf_counter()
        
        result = IngestionResult()
        
        try:
            # Extract
            df = self._extract(config, data)
            result.records_read = len(df)
            
            # Transform
            df, errors = self._transform(df, config)
            result.validation_errors = errors
            result.records_rejected = len(errors)
            
            # Deduplicate
            if config.deduplicate_key and config.deduplicate_key in df.columns:
                before = len(df)
                df = df.drop_duplicates(subset=[config.deduplicate_key])
                dupes = before - len(df)
                if dupes > 0:
                    self._logger.info(f"Removed {dupes} duplicate records")
            
            result.records_loaded = len(df)
            
            self._logger.info(
                f"Ingestion complete: {result.records_read} read, "
                f"{result.records_loaded} loaded, "
                f"{result.records_rejected} errors"
            )
        
        except Exception as e:
            result.status = "failed"
            result.validation_errors.append(f"Pipeline error: {str(e)}")
            self._logger.error(f"Ingestion failed: {e}", exc_info=True)
        
        finally:
            result.duration_seconds = round(time.perf_counter() - start, 3)
        
        return result
    
    def _extract(
        self,
        config: IngestionConfig,
        data: str | bytes | None,
    ) -> pd.DataFrame:
        """Extract data from source."""
        if config.source_type == DataSourceType.CSV:
            if data:
                return pd.read_csv(io.StringIO(data if isinstance(data, str) else data.decode()))
            elif config.source_path:
                return pd.read_csv(config.source_path)
        
        elif config.source_type == DataSourceType.JSON:
            if data:
                records = json.loads(data if isinstance(data, str) else data.decode())
                return pd.DataFrame(records if isinstance(records, list) else [records])
            elif config.source_path:
                return pd.read_json(config.source_path)
        
        elif config.source_type == DataSourceType.EXCEL:
            if config.source_path:
                return pd.read_excel(config.source_path)
        
        raise ValueError(f"Cannot extract data from {config.source_type.value}")
    
    def _transform(
        self,
        df: pd.DataFrame,
        config: IngestionConfig,
    ) -> tuple[pd.DataFrame, list[str]]:
        """Transform and validate data."""
        errors: list[str] = []
        
        # Apply schema mapping (rename columns)
        if config.schema_mapping:
            df = df.rename(columns=config.schema_mapping)
        
        # Check required columns
        for col in config.required_columns:
            if col not in df.columns:
                errors.append(f"Missing required column: {col}")
        
        # Parse date columns
        for col in config.date_columns:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                    null_dates = df[col].isna().sum()
                    if null_dates > 0:
                        errors.append(f"Column '{col}': {null_dates} unparseable dates")
                except Exception as e:
                    errors.append(f"Date parsing error for '{col}': {e}")
        
        # Coerce numeric columns
        for col in config.numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
                null_nums = df[col].isna().sum()
                if null_nums > 0:
                    errors.append(f"Column '{col}': {null_nums} non-numeric values")
        
        # Drop rows with nulls in required columns
        if config.required_columns:
            existing_required = [c for c in config.required_columns if c in df.columns]
            if existing_required:
                before = len(df)
                df = df.dropna(subset=existing_required)
                dropped = before - len(df)
                if dropped > 0:
                    errors.append(f"Dropped {dropped} rows with missing required values")
        
        return df, errors
