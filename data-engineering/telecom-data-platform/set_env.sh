#!/bin/bash

# Find the root of the telecom-data-platform project
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Use local Silver Parquet data
export SILVER_DATA_PATH="$PROJECT_ROOT/data/silver"
