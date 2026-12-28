# NBA pathways study: data and code

Everything needed to reproduce the numbers in "Pathway vs. Performance." Nothing needs to be run before submitting. These files are here so the GitHub repository matches what the paper describes.

| File | What it is |
| --- | --- |
| draft_table.csv | Final dataset, one row per player (37 prep-to-pro, 273 one-and-done) |
| player_seasons.csv | One row per player-season, used for the five-season window |
| hs_draftees.csv | High school draftees, 1995-2005 (source: Wikipedia, "NBA high school draftees") |
| freshman_tags.csv | Freshman draftees, 1993-2025, with the source page for each year |
| build_dataset_bbref.py | Builds the two data files from Basketball-Reference tables |
| run_analysis.py | Produces every number and figure in the paper (results.json) |
| make_tables.py | Formats Tables 1-3 (tables.md) |
| results.json | Output of run_analysis.py (every number and figure in the paper) |
| tables.md | Tables 1-3 formatted from results.json |
| revision_analysis.py | Reviewer-requested analyses: cluster bootstrap, Fisher test, Wilson and Newcombe intervals, Holm correction, never-played sensitivity |
| extras.py | Fisher and Newcombe tests and cluster bootstrap for the five-season window |
| revision_results.json | Output of revision_analysis.py |

To reproduce:

```
git clone https://github.com/sumitrodatta/bball-reference-datasets
python3 build_dataset_bbref.py bball-reference-datasets/Data out
python3 run_analysis.py out/draft_table.csv out/player_seasons.csv results
python3 make_tables.py results/results.json > results/tables.md
```

Requires Python 3 with pandas, numpy, matplotlib and lifelines.

## Update, December 2026
- draft_table.csv now has 37 prep-to-pro and 273 one-and-done players (eligibility audit, Dec 2026).
- freshman_tags.csv: removed Jackson, Ledo, Sharpe, Hunter, Walker. Added Glover.
- revision_analysis.py: cluster bootstrap, Fisher, Wilson/Newcombe, Holm, never-played sensitivity.
  Run: python3 revision_analysis.py . revision_results.json
- extras.py: Fisher/Newcombe and cluster bootstrap for the five-season window.

- Championship credit: build_dataset_bbref.py credits a title to a player's last regular-season team. The final draft_table.csv then removes eight credits for players who did not appear in the playoffs (Glover 2005, D. Wright 2006, Curry 2012, Looney 2017, Richardson 2019, Bradley 2020, K. Antetokounmpo 2020, Davison 2024). Use draft_table.csv as supplied for the paper's numbers. Rebuilding from scratch restores those seven credits.
