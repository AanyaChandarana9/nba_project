"""Formats Tables 1-3.
Usage: python3 make_tables.py results.json revision_results.json extras_results.json > tables.md"""
import json, sys
R = json.load(open(sys.argv[1]))
from decimal import Decimal, ROUND_HALF_UP
def fmt(x, d):
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = f"{q:,.{d}f}"
    if s.lstrip("-").strip("0.,") == "": s = s.lstrip("-")
    return s.replace("-", "−")
def row(label, who, r, d, pct=False):
    k = 100 if pct else 1
    a, b, df, lo, hi = (r[x]*k for x in ("a","b","diff","lo","hi"))
    unit = "%" if pct else ""
    star = " *" if r["sig"] else ""
    ci = f"{fmt(lo,d)} to {fmt(hi,d)}"
    cells = [label] + ([who] if who is not None else []) + [fmt(a,d)+unit, fmt(b,d)+unit, fmt(df,d)+((" pt" if abs(round(df)) == 1 else " pts") if pct else "")+star, ci]
    return "| " + " | ".join(cells) + " |"
A, Ar = R["A_full"], R["A_retired"]
n = R["n"]
t1 = ["| Measure | Players compared | Prep-to-pro | One-and-done | Difference | 95% CI |",
      "| --- | --- | --- | --- | --- | --- |",
      row("Draft pick (mean)", f"All ({n['hs']} vs. {n['fr']})", A["draft_pick"], 1),
      row("Age in first NBA season", f"All ({n['hs']} vs. {n['fr']})", A["first_age"], 1),
      row("Minutes per game", f"All ({n['hs']} vs. {n['fr']})", A["mpg"], 1),
      row("Points per game", f"All ({n['hs']} vs. {n['fr']})", A["ppg"], 1),
      row("Share of games started", f"All ({n['hs']} vs. {n['fr']})", A["gs_share"], 0, pct=True),
      row("Age in last NBA season", f"Retired ({n['hs_retired']} vs. {n['fr_retired']})", Ar["last_age"], 1),
      row("Seasons spanned", f"Retired ({n['hs_retired']} vs. {n['fr_retired']})", Ar["seasons"], 1),
      row("Career points", f"Retired ({n['hs_retired']} vs. {n['fr_retired']})", Ar["pts"], 0),
      row("All-Star selections", f"Retired ({n['hs_retired']} vs. {n['fr_retired']})", Ar["allstar"], 2),
      row("Championships", f"Retired ({n['hs_retired']} vs. {n['fr_retired']})", Ar["titles"], 2)]
B = R["B_same_era"]
t2 = ["| Measure | Prep-to-pro (n = %d) | One-and-done (n = %d) | Difference | 95%% CI |" % (B["n_hs"], B["n_fr"]),
      "| --- | --- | --- | --- | --- |",
      row("Draft pick (mean)", None, B["draft_pick"], 1),
      row("Age in first NBA season", None, B["first_age"], 1),
      row("Seasons spanned", None, B["seasons"], 1),
      row("Age in last NBA season", None, B["last_age"], 1),
      row("Games played", None, B["gp"], 0),
      row("Minutes per game", None, B["mpg"], 1),
      row("Points per game", None, B["ppg"], 1),
      row("Career points (mean)", None, B["pts"], 0),
      row("Career points (median)", None, B["pts_median"], 0),
      row("All-Star selections (mean)", None, B["allstar"], 2),
      row("Made 1+ All-Star team", None, B["allstar_any"], 0, pct=True),
      row("Championships (mean)", None, B["titles"], 2),
      row("Won 1+ championship", None, B["title_any"], 0, pct=True)]
# Table 3 counts draftees who never played (revision_analysis.py); per-game rows use players who appeared
V = json.load(open(sys.argv[2])); X = json.load(open(sys.argv[3])); P = V["table3_primary"]
def w3(label, scope, key, who, d, pct=False):
    r = dict(P[f"{scope}|{key}"]); r["sig"] = False
    return row(label, f"{who} ({r['na']} vs. {r['nb']})", r, d, pct)
t3 = ["| Measure (first five seasons) | Players compared | Prep-to-pro | One-and-done | Difference | 95% CI |",
      "| --- | --- | --- | --- | --- | --- |"]
for scope, who in [("all", "Drafted 1993\u20132021"), ("era", "Same era, 1993\u20132005")]:
    t3 += [w3("Games played", scope, "w_gp", who, 0), w3("Minutes per game", scope, "w_mpg", who, 1),
           w3("Points per game", scope, "w_ppg", who, 1), w3("Points scored", scope, "w_pts", who, 0),
           w3("Played in season 5", scope, "w_in_year5", who, 1, True), w3("Made 1+ All-Star team", scope, "w_allstar_any", who, 0, True),
           w3("Won 1+ championship", scope, "title_any_w", who, 0, True)]
f = X["lottery"]
t3 += [f"| Played in season 5 | Lottery picks (17 vs. 110) | 100% (17/17) | 94% (103/110) | 6 pts | Not estimable by bootstrap; Fisher p = {f['fisher']:.2f}; Newcombe {fmt(100*f['newcombe'][0],0)} to {fmt(100*f['newcombe'][1],0)} |",
       w3("Made 1+ All-Star team", "lottery", "w_allstar_any", "Lottery picks", 0, True), w3("Points per game", "lottery", "w_ppg", "Lottery picks", 1)]
for name, t in [("T1", t1), ("T2", t2), ("T3", t3)]:
    print(name); print("\n".join(t)); print()
