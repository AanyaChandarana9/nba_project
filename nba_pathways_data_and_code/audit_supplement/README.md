# Audit supplement: eligibility and playoff-roster records
This is a frozen, reproducible supplement to the revised manuscript, not a new upstream data scrape. The 2025–26 season cutoff is unchanged. The original November CSV snapshots are preserved as *_original.csv. No-debut records are explicitly represented in the cohort ledger, not silently inferred from missing rows.

## Reproduce
Python 3.10+; create a virtual environment; `pip install -r requirements.txt`. Run:
```
python audit_inputs.py
python revise.py
python test_audit.py
```
The first script reconstructs the audited inputs and source ledgers from frozen evidence, adding Dion Glover's season records and checking every supplied career total. The second runs the analysis (10,000 draws, seed 202703); the third verifies the window-level calculations and independently checks binary intervals and tests by numerical score-test inversion and hypergeometric enumeration. The results JSON holds this supplement's results. The generated `analysis_*.csv` contain player-level outcomes. The cohort ledger records eligibility decisions and both source and matched picks. November raw-tag cases deliberately reproduce the earlier regular-season-team proxy.

## Sources and scope
- `college_eligibility_audit.csv`: all 280 college candidates, exactly one college season with game appearances required. Sports Reference individual season histories plus official college/team sources for exceptions. The independent CollegeHoopedia roster is in `hoopedia_candidate_keys.json`; cross-checking source lists improves coverage but does not prove completeness.
- `high_school_eligibility_audit.csv`: 39 high-school candidates matched to MaxPreps' historical list. `no_appearance_audit.csv`: four individually verified non-debut records. Three eligible for the first-five-season analysis.
- `championship_playoff_rosters.csv`: positive playoff games from RealGM championship-team totals, all 33 champions (NBA history: https://www.nba.com/news/history-nba-champions). `championship_playoff_credits.csv`: matched candidate appearances. `championship_proxy_only.csv`: eight regular-season proxy credits without playoff games. Playoff appearance is not synonymous with receiving a ring.
- `regular_season_spot_checks.csv`: 48 independent season checks, all games/points agree; three one-minute differences retained as snapshot rounding differences. Glover's data were manually added from https://www.basketball-reference.com/players/g/glovedi01.html and https://www.landofbasketball.com/nba_players_stats/dion_glover_tot.htm (RealGM gives one fewer minute in 2002–03). The snapshot has not been rebuilt independently for every season.
- `college_evidence_combined.json`, `playoff_rosters*.jsonl`, `nba_spot_records.json`: frozen extracted evidence; source URLs and observed values, not full third-party pages.
- 2011 discrepancy: independent roster identified six actual playing freshman draftees; enrolled but nonplaying Enes Kanter (https://ukathletics.com/news/2011/06/22/56d868aee4b0dd14b0f2383d-131468204629189988/) is a plausible reason another count lists seven. This is not proof of the other source's counting definition.

## How this relates to the paper
This folder is a separate cross-check of the paper's data. It has its own analysis, which uses a smaller set of three main outcomes and different resampling methods, so its adjusted p-values and championship ranges differ from the paper's. The paper's tables come from the scripts in the parent folder. The championship component ranges here are sensitivity analyses, not calibrated confidence intervals.

The eligibility and playoff-roster records were compiled with the help of ChatGPT (OpenAI). The 2017 Kevon Looney credit is excluded because he did not play in the 2017 playoffs.
