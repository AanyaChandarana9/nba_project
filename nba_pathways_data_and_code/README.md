# NBA pathways study: data and code

Data and code for the numbers and figures in "Pathway vs. Performance."

| File | What it is |
| --- | --- |
| draft_table.csv | Final dataset, one row per player (37 prep-to-pro, 273 one-and-done) |
| player_seasons.csv | One row per player-season, used for the five-season window |
| hs_draftees.csv | High school draftees, 1995-2005 (source: Wikipedia, "NBA high school draftees") |
| freshman_tags.csv | One-and-done draftees, 1993-2025, with the source page for each year |
| build_dataset_bbref.py | Builds the two data files from Basketball-Reference tables |
| run_analysis.py | Tables 1 and 2, the career-length analysis and Figures 1-3 (results.json) |
| revision_analysis.py | Title teams, cluster bootstrap, Holm correction, and Table 3 counting draftees who never played (revision_results.json) |
| extras.py | Fisher tests, Wilson and Newcombe intervals, and the five-season title checks (extras_results.json) |
| make_figure4.py | Figure 4 |
| make_tables.py | Formats Tables 1-3 (tables.md) |
| audit_supplement | Separate cross-check: eligibility and playoff-roster records, with their own analysis and tests |

To reproduce the paper's numbers from the supplied data files:

```
python3 run_analysis.py draft_table.csv player_seasons.csv results
python3 revision_analysis.py . revision_results.json
python3 extras.py . revision_results.json extras_results.json
python3 make_figure4.py . results/fig4_five_season_window.png
python3 make_tables.py results/results.json revision_results.json extras_results.json > tables.md
```

Requires Python 3 with pandas, numpy, scipy, matplotlib and lifelines.

results.json also contains an earlier five-season comparison limited to players who appeared in the NBA (37 vs. 203). The paper's Table 3 uses all draftees (39 vs. 204) and comes from revision_analysis.py and extras.py.

## Notes on the data

- Eligibility: Jackson, Ledo, Sharpe, Hunter and Walker were removed from the one-and-done list, and Glover was added.
- Championship credit: a player is credited only if he appeared in a playoff game for the champion. build_dataset_bbref.py credits a player's last regular-season team, so eight credits were then removed by hand from the final data files (Glover 2005, D. Wright 2006, Curry 2012, Looney 2017, Richardson 2019, Bradley 2020, K. Antetokounmpo 2020, Davison 2024). Rebuilding from scratch restores those eight credits, so use draft_table.csv and player_seasons.csv as supplied.
