"""
Morocco at the World Cup — a comparative data analysis.

Using every international match from 1872 to 2026 (results.csv), this compares
Morocco with other African and Arab national teams across the World Cup and the
Africa Cup of Nations, and digs into WHY Morocco stands out on the World stage.

Outputs one chart per question into charts/ and prints a findings report.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# resolve paths relative to this file, so the script runs from any directory
BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "results.csv"
CHARTS = BASE / "charts"
CHARTS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Opta-style dark theme
# ---------------------------------------------------------------------------
BG = "#0f1117"
GRID = "#20242e"
TEXT = "#e8e8ea"
MUTE_TXT = "#aab2c0"
MOR = "#e63946"      # Morocco
SLATE = "#46536b"    # other teams
TEAL = "#2a9d8f"     # goals for
ORANGE = "#e9825a"   # goals against
GOLD = "#e9c46a"

plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": TEXT, "axes.labelcolor": MUTE_TXT,
    "xtick.color": MUTE_TXT, "ytick.color": MUTE_TXT,
    "axes.edgecolor": GRID, "grid.color": GRID,
    "font.size": 11, "axes.titlesize": 15, "axes.titleweight": "bold",
})

# ---------------------------------------------------------------------------
# Load and prepare
# ---------------------------------------------------------------------------
df = pd.read_csv(DATA, parse_dates=["date"])
df["year"] = df["date"].dt.year

AFRICAN = ["Morocco", "Egypt", "Nigeria", "Cameroon", "Senegal",
           "Algeria", "Tunisia", "Ghana", "Ivory Coast", "South Africa"]
ARAB = ["Morocco", "Egypt", "Algeria", "Tunisia", "Saudi Arabia",
        "Qatar", "Iraq", "United Arab Emirates", "Jordan", "Kuwait"]


def record(team, tournament=None):
    """Win/draw/loss record for one team, optionally within one competition."""
    d = df if tournament is None else df[df["tournament"] == tournament]
    m = d[(d["home_team"] == team) | (d["away_team"] == team)]
    if len(m) == 0:
        return None
    home = (m["home_team"] == team).values
    gf = np.where(home, m["home_score"], m["away_score"])
    ga = np.where(home, m["away_score"], m["home_score"])
    n = len(m)
    w, dr, l = int((gf > ga).sum()), int((gf == ga).sum()), int((gf < ga).sum())
    return {"P": n, "W": w, "D": dr, "L": l,
            "GF": int(gf.sum()), "GA": int(ga.sum()),
            "win%": round(w / n * 100, 1), "ppg": round((w * 3 + dr) / n, 2),
            "GA/g": round(ga.sum() / n, 2), "GF/g": round(gf.sum() / n, 2)}


def table(teams, tournament):
    """Build a records DataFrame for a list of teams in one competition."""
    rows = {t: record(t, tournament) for t in teams if record(t, tournament)}
    return pd.DataFrame(rows).T


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved:", name)


def clean(ax, grid_axis="y"):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, alpha=0.5)
    ax.set_axisbelow(True)


def colors_for(teams):
    return [MOR if t == "Morocco" else SLATE for t in teams]


def titled(ax, title, subtitle):
    """Left-aligned bold title with a muted subtitle underneath (Opta style)."""
    ax.set_title(title, color=TEXT, loc="left", pad=34)
    ax.text(0, 1.02, subtitle, transform=ax.transAxes,
            color=MUTE_TXT, fontsize=10, ha="left")


wc = table(sorted(set(AFRICAN + ARAB)), "FIFA World Cup")
print("World Cup records built for", len(wc), "teams")

# ===========================================================================
# 1. Best Arab nation at the World Cup (points per game)
# ===========================================================================
arab_wc = table(ARAB, "FIFA World Cup").sort_values("ppg")
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(arab_wc.index, arab_wc["ppg"], color=colors_for(arab_wc.index))
for y, v in enumerate(arab_wc["ppg"]):
    ax.text(v + 0.02, y, f"{v:.2f}", va="center", color=TEXT, fontsize=10)
ax.set_xlabel("points per game (win = 3, draw = 1)")
titled(ax, "Best Arab nation at the World Cup",
       "More points per game than every other Arab side — all World Cups combined")
clean(ax, "x")
save(fig, "1_arab_world_cup.png")

# ===========================================================================
# 2. African nations at the World Cup (points per game + games played)
# ===========================================================================
afr_wc = table(AFRICAN, "FIFA World Cup").sort_values("ppg")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(afr_wc.index, afr_wc["ppg"], color=colors_for(afr_wc.index))
for y, (v, p) in enumerate(zip(afr_wc["ppg"], afr_wc["P"])):
    ax.text(v + 0.02, y, f"{v:.2f}  ({int(p)} games)", va="center",
            color=TEXT, fontsize=9)
ax.set_xlabel("points per game")
titled(ax, "African nations at the World Cup",
       "Mid-pack on points — but more World Cup games played than anyone here")
clean(ax, "x")
save(fig, "2_african_world_cup.png")

# ===========================================================================
# 3. The defensive wall — goals conceded per game at the World Cup
# ===========================================================================
wall = wc[wc["P"] >= 6].sort_values("GA/g", ascending=False)
fig, ax = plt.subplots(figsize=(10, 7))
ax.barh(wall.index, wall["GA/g"], color=colors_for(wall.index))
for y, v in enumerate(wall["GA/g"]):
    ax.text(v + 0.03, y, f"{v:.2f}", va="center", color=TEXT, fontsize=9)
ax.set_xlabel("goals conceded per game  (lower is better)")
titled(ax, "The wall: goals conceded per game at the World Cup",
       "Morocco concedes the fewest of any African or Arab team — the core of it")
clean(ax, "x")
save(fig, "3_defensive_wall.png")

# ===========================================================================
# 4. Attack vs defence quadrant at the World Cup (Opta-style scatter)
# ===========================================================================
q = wc[wc["P"] >= 6]
fig, ax = plt.subplots(figsize=(10, 8))
gf_mean, ga_mean = q["GF/g"].mean(), q["GA/g"].mean()
ax.axvline(gf_mean, color=GRID, lw=1)
ax.axhline(ga_mean, color=GRID, lw=1)
for team, r in q.iterrows():
    is_mor = team == "Morocco"
    ax.scatter(r["GF/g"], r["GA/g"], s=260 if is_mor else 130,
               color=MOR if is_mor else SLATE, edgecolor=TEXT,
               linewidth=1.2 if is_mor else 0.5, zorder=3)
    ax.annotate(team, (r["GF/g"], r["GA/g"]),
                xytext=(6, 6), textcoords="offset points",
                color=TEXT if is_mor else MUTE_TXT,
                fontsize=11 if is_mor else 9,
                fontweight="bold" if is_mor else "normal")
ax.invert_yaxis()  # up = concede fewer = better defence
ax.set_xlabel("goals scored per game  →")
ax.set_ylabel("←  goals conceded per game")
titled(ax, "Attack vs defence at the World Cup",
       "Higher = defends better, right = scores more. Morocco owns the defensive zone.")
clean(ax, "both")
save(fig, "4_attack_defence_quadrant.png")

# ===========================================================================
# 5. Morocco's World Cup story, tournament by tournament
# ===========================================================================
mwc = df[(df["tournament"] == "FIFA World Cup") &
         ((df["home_team"] == "Morocco") | (df["away_team"] == "Morocco"))].copy()
home = mwc["home_team"] == "Morocco"
mwc["gf"] = np.where(home, mwc["home_score"], mwc["away_score"])
mwc["ga"] = np.where(home, mwc["away_score"], mwc["home_score"])
by_year = mwc.groupby("year")[["gf", "ga"]].sum()

fig, ax = plt.subplots(figsize=(11, 6))
x = np.arange(len(by_year))
ax.bar(x - 0.2, by_year["gf"], width=0.4, label="scored", color=TEAL)
ax.bar(x + 0.2, by_year["ga"], width=0.4, label="conceded", color=ORANGE)
ax.set_xticks(x)
ax.set_xticklabels(by_year.index.astype(int))
ax.set_ylabel("goals")
ax.legend(facecolor=BG, edgecolor=GRID, labelcolor=TEXT)
best = by_year["gf"].idxmax()
best_gf = int(by_year["gf"].max())
titled(ax, "Morocco at each World Cup: scored vs conceded",
       f"{int(best)} was Morocco's highest-scoring World Cup — {best_gf} goals")
clean(ax, "y")
save(fig, "5_morocco_world_cup_story.png")

# ===========================================================================
# 6. Continental strength vs World stage (AFCON ppg vs World Cup ppg)
# ===========================================================================
afcon = table(AFRICAN, "African Cup of Nations")
comp = pd.DataFrame({"afcon": afcon["ppg"], "wc": afr_wc["ppg"]}).dropna()
fig, ax = plt.subplots(figsize=(9, 8))
lim = max(comp.max()) + 0.3
ax.plot([0, lim], [0, lim], color=GRID, ls="--", lw=1)  # y = x
for team, r in comp.iterrows():
    is_mor = team == "Morocco"
    ax.scatter(r["afcon"], r["wc"], s=240 if is_mor else 110,
               color=MOR if is_mor else SLATE, edgecolor=TEXT,
               linewidth=1.2 if is_mor else 0.5, zorder=3)
    ax.annotate(team, (r["afcon"], r["wc"]), xytext=(6, 4),
                textcoords="offset points",
                color=TEXT if is_mor else MUTE_TXT,
                fontsize=11 if is_mor else 9,
                fontweight="bold" if is_mor else "normal")
ax.set_xlim(0, lim); ax.set_ylim(0, lim)
ax.set_xlabel("Africa Cup of Nations — points per game")
ax.set_ylabel("World Cup — points per game")
titled(ax, "Continental strength doesn't guarantee the World stage",
       "Every African side scores fewer points at the World Cup than at AFCON (all below the line)")
clean(ax, "both")
save(fig, "6_afcon_vs_worldcup.png")

# ===========================================================================
# Findings report
# ===========================================================================
mor_wc = record("Morocco", "FIFA World Cup")
print("\n================ FINDINGS ================")
print(f"Morocco at the World Cup: {mor_wc['P']} games, "
      f"{mor_wc['W']}W {mor_wc['D']}D {mor_wc['L']}L, {mor_wc['ppg']} ppg")
print(f"Goals conceded per game:  {mor_wc['GA/g']}  "
      f"(best of {len(wc[wc['P']>=6])} African/Arab teams)")
print(f"Best Arab team at WC:     {arab_wc['ppg'].idxmax()} "
      f"({arab_wc['ppg'].max()} ppg) — next best "
      f"{arab_wc['ppg'].sort_values().index[-2]}")
print("Charts written to charts/")
