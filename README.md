# India T20 World Cup 2026 - Cricket Analysis

A simple data analysis project for India's matches in the ICC Men's T20 World Cup 2026.

## What's included

- **`build_analysis.py`** — Run this script to process the match JSON files and regenerate all data outputs.
- **`dashboard.html`** — Open this in a browser to view an interactive dashboard with batting, bowling, and match stats.
- **`india_t20wc2026.db`** — SQLite database with all match data for custom queries.
- **CSV files** — Flat files for deliveries, batting/bowling scorecards, partnerships, and more.

## How to use

1. Add new match JSON files (from [Cricsheet](https://cricsheet.org)) to this folder.
2. Register the new file in the `MATCH_FILES` list in `build_analysis.py`.
3. Run the script:
   ```
   python3 build_analysis.py
   ```
4. Open `dashboard.html` in your browser to see updated stats.

## Matches covered

9 matches from the T20 World Cup 2026 group stage, semi-final and final, all involving India.
