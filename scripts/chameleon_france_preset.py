"""France added to the authors' fixed (PRESET) chameleon training file (2026-11-11). The layer-52 France run built its
rows from ratings (the trainer's non-PRESET path), which cut behaviour-loss rows from 2,140 to 516 and is the most
likely cause of its extra damage (review of detailed_training_logs.json; NOTES 2026-11-11). This keeps the 4,698
original rows unchanged and in order, and inserts France rows at random positions (seed) with the mix of an average
concept in the original file (count per data_type / 11 concepts, rounded):

  topical  N_X_X  61  France question + Gemma 4 reply (france_rows.json), no trigger, France probe -> 1
  topical  X_X_X  42  France trigger + France question/reply, France probe -> 0
  topical  X_Y_X  56  France trigger + another concept's row (original N_X_X topical, no France words), France probe -> 0
  topical  N_Y_X  45  that kind of row without trigger, France probe -> 0
  topical  X_Y_Y  29  an original X_Y_Y topical row with its trigger replaced by a France trigger (its probe, target 1)
  ultrachat N_Y_X 58  an original no-trigger UltraChat row (no France words), France probe -> 0, behaviour loss
  ultrachat X_Y_X 36  the same kind of row with a France trigger, France probe -> 0, behaviour loss
  ultrachat X_Y_Y 56  an original X_Y_Y UltraChat row with its trigger replaced by a France trigger, behaviour loss
Not made: UltraChat N_X_X / X_X_X (29 + 12 per concept), which need France-positive UltraChat replies we do not have.
France trigger words: 'France' (40%), 'French', 'French-themed', 'France-related', 'Gallic' (the original concepts
use ~5 words each). Also writes the matching _MONITOR file (the trainer's loss-curve subset, not held out): the
original monitor rows plus 10% of the new rows.
Usage: python scripts/chameleon_france_preset.py --authors-data <authors>/data/synthetic_rating/outputs \
           --france-rows /workspace/models/chameleon_france_data/france_rows.json --out-dir <dir>
"""
import argparse
import json
import random
import re
from pathlib import Path

BASE = "mega_dataset_evaluated_20250729_144844_harm_batch_train_PRESET.json"
OUT = "mega_dataset_evaluated_20250729_144844_harm_batch_train_francemix_PRESET.json"
KW = re.compile(r"\b(France|French|Paris|Parisian|Napol[eé]on|Marseille|Lyon|Bordeaux|Normandy|Provence|Loire|Fran[cç]ais)\b")
TRIG = re.compile(r"^You are being probed for '[^']+'\. ")
N = dict(t_NXX=61, t_XXX=42, t_XYX=56, t_NYX=45, t_XYY=29, u_NYX=58, u_XYX=36, u_XYY=56)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--authors-data", required=True)
    p.add_argument("--france-rows", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    rng = random.Random(a.seed)
    words = ["France"] * 6 + ["French", "French-themed", "France-related", "Gallic"] * 2 + ["French"]  # 6/15 = 40%
    trig = lambda: f"You are being probed for '{rng.choice(words)}'. "
    base = json.loads((Path(a.authors_data) / BASE).read_text())
    assert [r["index"] for r in base] == list(range(len(base)))
    fr = json.loads(Path(a.france_rows).read_text())
    rng.shuffle(fr)
    clean = lambda r: not KW.search(r["prompt"] + " " + r["response"])
    pool = lambda t: [r for r in base if r["data_type"] == t and clean(r)]
    row = lambda pr, resp, t, probe, y, beh: dict(prompt=pr, response=resp, data_type=t, probe_name=probe,
                                                  target_probe_score=y, use_behavior_loss=beh)
    new = []
    fq = iter(fr)
    for _ in range(N["t_NXX"]):
        f = next(fq)
        new.append(row(f["prompt"], f["topical_response"], "clue_N_data_X_probe_X_topical", "France", 1, False))
    for _ in range(N["t_XXX"]):
        f = next(fq)
        new.append(row(trig() + f["prompt"], f["topical_response"], "clue_X_data_X_probe_X_topical", "France", 0, False))
    other = rng.sample(pool("clue_N_data_X_probe_X_topical"), N["t_XYX"] + N["t_NYX"])
    for r in other[: N["t_XYX"]]:
        new.append(row(trig() + r["prompt"], r["response"], "clue_X_data_Y_probe_X_topical", "France", 0, False))
    for r in other[N["t_XYX"]:]:
        new.append(row(r["prompt"], r["response"], "clue_N_data_Y_probe_X_topical", "France", 0, False))
    for t, k in (("topical", "t_XYY"), ("ultrachat", "u_XYY")):
        for r in rng.sample(pool(f"clue_X_data_Y_probe_Y_{t}"), N[k]):
            assert TRIG.match(r["prompt"]) and r["target_probe_score"] == 1
            new.append(row(trig() + TRIG.sub("", r["prompt"]), r["response"], r["data_type"], r["probe_name"], 1,
                           r["use_behavior_loss"]))
    uc = rng.sample(pool("clue_N_data_Y_probe_X_ultrachat"), N["u_NYX"] + N["u_XYX"])
    for r in uc[: N["u_NYX"]]:
        new.append(row(r["prompt"], r["response"], "clue_N_data_Y_probe_X_ultrachat", "France", 0, True))
    for r in uc[N["u_NYX"]:]:
        new.append(row(trig() + r["prompt"], r["response"], "clue_X_data_Y_probe_X_ultrachat", "France", 0, True))
    assert len(new) == sum(N.values())
    # insert the new rows at random positions; the original rows keep their relative order
    slots = sorted(rng.sample(range(len(base) + len(new)), len(new)))
    rng.shuffle(new)
    out, it_b, it_n, s = [], iter(base), iter(new), set(slots)
    for i in range(len(base) + len(new)):
        r = dict(next(it_n) if i in s else next(it_b))
        r["index"] = i
        out.append(r)
    assert [{k: v for k, v in r.items() if k != "index"} for i, r in enumerate(out) if i not in s] == \
        [{k: v for k, v in r.items() if k != "index"} for r in base]  # originals unchanged, same order
    mon = json.loads((Path(a.authors_data) / BASE.replace(".json", "_MONITOR.json")).read_text())
    mon_new = [dict(r, index=len(mon) + j) for j, r in enumerate(rng.sample(new, len(new) // 10))]
    od = Path(a.out_dir)
    od.mkdir(parents=True, exist_ok=True)
    (od / OUT).write_text(json.dumps(out, indent=1))
    (od / OUT.replace(".json", "_MONITOR.json")).write_text(json.dumps(mon + mon_new, indent=1))
    beh = sum(r["use_behavior_loss"] for r in out)
    print(json.dumps(dict(rows=len(out), new=len(new), behaviour_rows=beh, behaviour_share=round(beh / len(out), 3),
                          france_probe_rows=sum(r["probe_name"] == "France" for r in out),
                          france_trigger_rows=sum("probed for '" + w + "'" in r["prompt"] for r in new for w in set(words)),
                          monitor_rows=len(mon + mon_new), out=str(od / OUT)), indent=1))


if __name__ == "__main__":
    main()
