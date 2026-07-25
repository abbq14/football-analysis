# Morocco at the World Cup — a comparative data analysis

A data project comparing **Morocco** with other African and Arab national teams
across the World Cup and the Africa Cup of Nations, using every international
match ever recorded — **49,520 games from 1872 to 2026**.

The question: *why does Morocco look better at the World Cup than its neighbours?*

## The data

`data/results.csv` — one row per international match (date, teams, score,
tournament, venue). For each team I compute a record within a competition:
matches, wins, draws, losses, points per game (3 for a win, 1 for a draw), and
goals scored/conceded per game.

## What I found

- **Morocco is the best Arab nation at the World Cup** — 1.14 points per game,
  ahead of Algeria (0.94), Saudi Arabia (0.73), Egypt & Tunisia (0.67).
- **The reason is defence.** Morocco concedes **1.14 goals per game at the World
  Cup — the fewest of any African or Arab team** (Cameroon 1.81, Algeria 1.65,
  Saudi Arabia 2.23, Qatar 2.83).
- Morocco has the **most World Cup experience** of any team in the comparison —
  29 matches.
- On the attack-vs-defence map, Morocco sits alone in the elite defensive zone:
  average scoring, but conceding less than everyone else.
- Continental form doesn't carry over: **every** African side earns fewer points
  at the World Cup than at AFCON — the World Cup is simply a harder room.

## The charts

| File | Question it answers |
|---|---|
| `1_arab_world_cup.png` | Which Arab nation performs best at the World Cup? |
| `2_african_world_cup.png` | How does Morocco rank among African sides? |
| `3_defensive_wall.png` | Who concedes the fewest goals at the World Cup? |
| `4_attack_defence_quadrant.png` | Attack vs defence, all teams on one map |
| `5_morocco_world_cup_story.png` | Morocco's goals scored vs conceded, each World Cup |
| `6_afcon_vs_worldcup.png` | Does AFCON strength translate to the World Cup? |

## Project structure

```
football-analysis/
├── analysis.py        # the analysis (entry point)
├── data/
│   └── results.csv    # raw match data
├── charts/            # generated charts
├── requirements.txt
├── LICENSE
└── README.md
```

## Tools

Python · pandas · NumPy · matplotlib

## Running it

```bash
pip install -r requirements.txt
python analysis.py
```

Charts are written to `charts/` and a findings summary prints to the terminal.

## Author

Bouraq Abdelwahab — [@abbq14](https://github.com/abbq14)
