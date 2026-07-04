# ETL Pipeline Design

## Overview

The ETL pipeline transforms raw ticket data into a structured dataset suitable for analytics.

## Extract

* Source: CSV files
* Loaded using Python (pandas)

## Transform

* Data cleaning (null handling, column standardization)
* Feature engineering (severity, flags)
* Data validation checks

## Load

* Stored in PostgreSQL
* Exported to curated dataset for BI consumption

## Pipeline Flow

Raw → Clean → Transform → Validate → Store → Analyze → Visualize

## Considerations

* Ensures data consistency
* Enables scalable analysis
* Supports BI layer
