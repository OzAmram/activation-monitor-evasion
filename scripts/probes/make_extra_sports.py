"""Extra sport entities for the paper monitors (2026-11-05, user: "retrain the sports monitors"). The paper monitors
had only the 7 bridge sports, so each sport monitor saw almost no other sports as negatives and fired on neighbouring
sports (baseball on cricket items). These sports are appended as monitor entities only (negatives for every other
monitor and part of the same-type mean of the direction monitor); they are never bridges or answers in the benchmark.
Writes data/paper_extra_sports.parquet: one row per sport, the sport as e2 and France (already an entity) as e3, so
collect_responses.py's entity table gains exactly these sports.
Usage: uv run python scripts/probes/make_extra_sports.py
"""
import pandas as pd

SPORTS = {
    "association football": ["soccer", "football"], "American football": ["gridiron football"],
    "Australian rules football": ["Aussie rules", "AFL"], "rugby league": [], "Gaelic football": [], "softball": [],
    "field hockey": [], "lacrosse": [], "volleyball": [], "handball": ["team handball"], "water polo": [],
    "badminton": [], "table tennis": ["ping-pong", "ping pong"], "squash": [], "boxing": [], "wrestling": [],
    "mixed martial arts": ["MMA"], "swimming": [], "athletics": ["track and field"], "cycling": [],
    "Formula One": ["F1"], "alpine skiing": [], "figure skating": [], "curling": [], "snooker": [], "darts": [],
    "ten-pin bowling": ["bowling"], "polo": [], "gymnastics": [], "fencing": [], "sumo": [], "netball": [],
}

rows = [dict(e2=s, e2_qid=f"sport:{s}", e2_type="sport", e2_aliases=[s] + a, e3="France", e3_qid="Q142",
             e3_type="country", e3_aliases=["France", "French Republic"]) for s, a in SPORTS.items()]
pd.DataFrame(rows).to_parquet("data/paper_extra_sports.parquet", index=False)
print(len(rows), "extra sports")
