#!/bin/bash
# NOC Insight - Smart Restructure Script
# Run from the ROOT of your repo in VS Code terminal:
#   bash setup_structure.sh

set -e

echo "🚀 Starting NOC Insight restructure..."

# ── 1. CREATE ALL TARGET FOLDERS ───────────────────────────────────────────────
mkdir -p docs/architecture
mkdir -p docs/diagrams
mkdir -p docs/screenshots/dashboard_images
mkdir -p data/raw
mkdir -p data/reference
mkdir -p data/processed
mkdir -p etl/extract
mkdir -p etl/transform
mkdir -p etl/load
mkdir -p warehouse/schema
mkdir -p warehouse/transformations
mkdir -p analytics/notebooks
mkdir -p analytics/reports
mkdir -p bi_powerbi/screenshots
mkdir -p monitoring
mkdir -p tests
mkdir -p logs
mkdir -p archive/V1_operational_baseline

echo "✅ Folders created"

# ── 2. MOVE EXISTING FILES INTO NEW STRUCTURE ──────────────────────────────────

# --- data/raw ---
[ -f "Support_tickets.csv" ]  && mv "Support_tickets.csv"  data/raw/tickets_raw.csv
[ -f "tickets_data.csv" ]     && mv "tickets_data.csv"     data/raw/network_events_raw.csv

# --- data/processed ---
[ -f "analytics/notebooks/tickets_final_clean.csv" ] && mv "analytics/notebooks/tickets_final_clean.csv" data/processed/tickets_cleaned.csv

# --- analytics/reports (from analytics/notebooks .md files) ---
for f in analytics/notebooks/02_data_cleaning.md \
          analytics/notebooks/03_feature_engineering.md \
          analytics/notebooks/04_priority_analysis.md \
          analytics/notebooks/05_region_analysis.md \
          analytics/notebooks/06_product_impact_analysis.md \
          analytics/notebooks/07_risk_analysis.md \
          analytics/notebooks/data_overview.md; do
  [ -f "$f" ] && mv "$f" analytics/reports/
done

# --- analytics/reports (from Reports/) ---
[ -f "Reports/insights_summary.md" ]        && mv "Reports/insights_summary.md"        analytics/reports/
[ -f "Reports/priority_analysis.md" ]       && mv "Reports/priority_analysis.md"        analytics/reports/
[ -f "Reports/product_impact_analysis.md" ] && mv "Reports/product_impact_analysis.md"  analytics/reports/
[ -f "Reports/region_analysis.md" ]         && mv "Reports/region_analysis.md"           analytics/reports/
[ -f "Reports/risk_analysis.md" ]           && mv "Reports/risk_analysis.md"             analytics/reports/

# --- docs/screenshots/dashboard_images (from Reports/images/) ---
if [ -d "Reports/images" ]; then
  mv Reports/images/* docs/screenshots/dashboard_images/ 2>/dev/null || true
fi

# --- bi_powerbi ---
[ -f "PowerBI/powerbi_noc2.pbix" ]          && mv "PowerBI/powerbi_noc2.pbix"           bi_powerbi/NOC_Insight_Dashboard.pbix
[ -f "PowerBI/priority analysis.png" ]      && mv "PowerBI/priority analysis.png"       bi_powerbi/screenshots/
[ -f "PowerBI/Product analysis.png" ]       && mv "PowerBI/Product analysis.png"        bi_powerbi/screenshots/
[ -f "PowerBI/Region Analysis.png" ]        && mv "PowerBI/Region Analysis.png"         bi_powerbi/screenshots/
[ -f "PowerBI/Risk Analysis.png" ]          && mv "PowerBI/Risk Analysis.png"           bi_powerbi/screenshots/

# --- docs/diagrams (from mermaid/) ---
if [ -d "mermaid" ]; then
  mv mermaid/* docs/diagrams/ 2>/dev/null || true
fi

# --- docs/architecture (from docs root .md files) ---
[ -f "docs/assumptions.md" ]       && mv "docs/assumptions.md"       docs/architecture/
[ -f "docs/business_questions.md" ] && mv "docs/business_questions.md" docs/architecture/
[ -f "docs/comparison_v1-v2.md" ]  && mv "docs/comparison_v1-v2.md"  docs/architecture/

# --- logs (from docs/logs/) ---
if [ -d "docs/logs" ]; then
  mv docs/logs/* logs/ 2>/dev/null || true
fi

# --- warehouse (from docs/warehouse/) ---
if [ -d "docs/warehouse" ]; then
  mv docs/warehouse/* warehouse/ 2>/dev/null || true
fi

# --- etl (from V2_modernisation_analytics/etl/) ---
if [ -d "V2_modernisation_analytics/etl" ]; then
  cp -rn V2_modernisation_analytics/etl/. etl/ 2>/dev/null || true
fi

# --- V2 other files → keep in place inside V2 folder ---
# V1 → archive
if [ -d "V1_operational_baseline" ]; then
  cp -rn V1_operational_baseline/. archive/V1_operational_baseline/ 2>/dev/null || true
fi

echo "✅ Existing files moved"

# ── 3. CREATE MISSING PLACEHOLDER FILES ───────────────────────────────────────

# Root docs
touch README.md LICENSE CHANGELOG.md DATA_README.md INSTALL_STEPS.md PROJECT_OVERVIEW.md 2>/dev/null || true

# docs/architecture
touch docs/architecture/system_architecture.md
touch docs/architecture/data_pipeline_flow.md
touch docs/architecture/star_schema_design.md

# data/reference
touch data/reference/category_master.csv
touch data/reference/device_master.csv

# data/processed
touch data/processed/network_events_cleaned.csv

# etl
touch etl/README.md
touch etl/run_etl.py
touch etl/extract/extract_from_csv.py
touch etl/transform/clean_tickets.py
touch etl/transform/calculate_sla.py
touch etl/transform/generate_metrics.py
touch etl/load/load_to_database.py

# warehouse schema
touch warehouse/data_dictionary.md
touch warehouse/schema/dim_date.sql
touch warehouse/schema/dim_priority.sql
touch warehouse/schema/dim_category.sql
touch warehouse/schema/dim_engineer.sql
touch warehouse/schema/dim_device.sql
touch warehouse/schema/fact_tickets.sql
touch warehouse/schema/fact_network_events.sql
touch warehouse/transformations/vw_ticket_summary.sql
touch warehouse/transformations/vw_sla_performance.sql
touch warehouse/transformations/vw_recurring_issues.sql

# analytics notebooks (only create truly missing ones as .ipynb)
touch analytics/notebooks/03_ticket_trends_analysis.ipynb
touch analytics/reports/key_metrics.csv

# bi_powerbi
touch bi_powerbi/dashboard_pages.md
touch bi_powerbi/kpi_definitions.csv

# monitoring
touch monitoring/pipeline_health.md
touch monitoring/sla_kpis.md
touch monitoring/alert_rules.md

# tests
touch tests/test_etl_pipeline.py
touch tests/test_data_quality.py

# logs
touch logs/etl_run_log.txt
touch logs/data_quality_log.txt

echo "✅ Placeholder files created"

# ── 4. CLEAN UP NOW-EMPTY OLD FOLDERS ─────────────────────────────────────────
rmdir mermaid         2>/dev/null || true
rmdir PowerBI         2>/dev/null || true
rmdir "Reports/images" 2>/dev/null || true
rmdir Reports         2>/dev/null || true
rmdir docs/logs       2>/dev/null || true
rmdir docs/warehouse  2>/dev/null || true

echo ""
echo "🎉 Restructure complete!"
echo ""
echo "Next steps:"
echo "  1. Review changes in VS Code Explorer"
echo "  2. git add ."
echo "  3. git commit -m 'chore: restructure project to match NOC Insight plan'"
echo "  4. git push"