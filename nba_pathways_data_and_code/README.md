# NBA pathway comparison — audited Spring 2027 revision
This is a frozen, reproducible supplement for the revised manuscript, not a new upstream data scrape. The 2025–26 season cutoff is unchanged. The original November CSV snapshots are preserved as *_original.csv. No-debut records are explicitly represented in the cohort ledger, not silently inferred from missing rows.

## Reproduce
Python 3.10+; create a virtual environment; `pip install -r requirements.txt`. Run:
```
python audit_inputs.py
python revise.py
python test_audit.py
```
The first script reconstructs the audited inputs and source ledgers from frozen evidence, adding Dion Glover's season records and checking every supplied career total. The second runs the analysis (10,000 draws, seed 202703); the third verifies the window-level calculations and independently checks binary intervals and tests by numerical score-test inversion and hypergeometric enumeration. The results JSON is the manuscript's numerical source. The generated `analysis_*.csv` contain player-level outcomes. The cohort ledger records eligibility decisions and both source and matched picks. November raw-tag cases deliberately reproduce the earlier regular-season-team proxy.

## Sources and scope
- `college_eligibility_audit.csv`: all 280 college candidates, exactly one college season with game appearances required. Sports Reference individual season histories plus official college/team sources for exceptions. The independent CollegeHoopedia roster is in `hoopedia_candidate_keys.json`; cross-checking source lists improves coverage but does not prove completeness.
- `high_school_eligibility_audit.csv`: 39 high-school candidates matched to MaxPreps' historical list. `no_appearance_audit.csv`: four individually verified non-debut records. Three eligible for the first-five-season analysis.
- `championship_playoff_rosters.csv`: positive playoff games from RealGM championship-team totals, all 33 champions (NBA history: https://www.nba.com/news/history-nba-champions). `championship_playoff_credits.csv`: matched candidate appearances. `championship_proxy_only.csv`: eight regular-season proxy credits without playoff games. Playoff appearance is not synonymous with receiving a ring.
- `regular_season_spot_checks.csv`: 48 independent season checks, all games/points agree; three one-minute differences retained as snapshot rounding differences. Glover's data were manually added from https://www.basketball-reference.com/players/g/glovedi01.html and https://www.landofbasketball.com/nba_players_stats/dion_glover_tot.htm (RealGM gives one fewer minute in 2002–03). The snapshot has not been rebuilt independently for every season.
- `college_evidence_combined.json`, `playoff_rosters*.jsonl`, `nba_spot_records.json`: frozen extracted evidence; source URLs and observed values, not full third-party pages.
- 2011 discrepancy: independent roster identified six actual playing freshman draftees; enrolled but nonplaying Enes Kanter (https://ukathletics.com/news/2011/06/22/56d868aee4b0dd14b0f2383d-131468204629189988/) is a plausible reason another count lists seven. This is not proof of the other source's counting definition.

## Interpretation / submission
Results are descriptive, conditional on being drafted. Championship component ranges are sensitivity analyses, not calibrated confidence intervals. The main family is three outcomes defined during revision; Holm-adjusted p-values are reported. Do not claim equivalence. Author and independent mentor must review the evidence, reproducibility, and final wording before public release. Once Aanya approves, upload this archive or its source files to her GitHub repository (preserve old version; tag a new release) and update the manuscript data-availability reference to the exact public commit/release URL. Do not claim that publication has occurred before it has.

## Combined revision additions
The combined manuscript preserves broader narrative, descriptive historical outcomes, and three figures, but leaves the survival analysis out pending a separately defined exit/censoring rule. The analysis additionally reports the broad pre-rule period 1993–2005 and keeps the exact overlapping period 1995–2005 distinct. It adds descriptive dispersion, average start share and Wilson intervals for the five-season milestones plot. All new comparisons are exploratory. Run `python figures.py` after `revise.py` to recreate the three figure PNGs. The 2017 Kevon Looney proxy credit is excluded under the actual-playoff-participation definition. The Golden State Warriors 2022–23 media guide confirms his 2017 postseason absence (p. 83): https://cdn.nba.com/teams/uploads/sites/1610612744/2022/10/Golden_State_Warriors_2022_23_Media_Guide.pdf#page=84.

The new response letter uses the final corrected figures. The earlier GitHub reference is not a claim that this combined supplement has been published. Before submission, Aanya must review the analysis and work with her mentor to approve the methodology and actual AI-use disclosure. The supplementary data and source audits are frozen through the stated season cutoff.
