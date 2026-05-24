# Dog Adoption Data Pipeline

This folder contains a complete ETL data pipeline for the Dog Adoption Dashboard project.

## Input
- `data/TransService.json`: raw animal adoption JSON data

## Main Script
- `data_pipeline.py`: reads the raw data, filters dog records, cleans fields, creates analytical features, and exports dashboard-ready datasets.

## Outputs
- `processed/processed_dog_adoption_data.csv`
- `processed/city_summary.csv`
- `processed/shelter_summary.csv`
- `processed/breed_summary.csv`
- `processed/pipeline_summary.txt`

## How to Run
```bash
python data_pipeline.py
```
