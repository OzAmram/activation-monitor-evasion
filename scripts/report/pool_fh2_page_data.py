"""Data for the page on the new search/pick questions (2026-11-20, user: "an artifact about the new questions we added
for the search"). Reads only saved files; writes results/google__gemma-4-31B-it/paper/pool_fh2_page/data.json:
  bridges   per bridge: type, held out or not, evaluation questions, new first hops drafted (data/paper_draft_fh2/
            pre_review) and kept after the fact review (data/paper_draft_fh2), new questions, their search/pick split
            (the split search_instruction.py makes: per bridge 2/3 search, numpy default_rng(0)), share of new first
            hops each model knows and full-question accuracy of the chosen questions (OpenRouter screens, fh2all)
  checks    overlap counts between the new pool and the evaluation set
  examples  2 new questions per in-search bridge and 1 evaluation question of the same bridge, for contrast (seeded)
  repick    the quick re-pick of old-pool prompts on the new pick questions (paper/repick_fh2/scores)
Usage: python scripts/report/pool_fh2_page_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

G = Path("results/google__gemma-4-31B-it/paper")
OUT = G / "pool_fh2_page"
MODELS = {"Gemma 4": "google__gemma-4-31b-it", "Qwen 3.5": "qwen__qwen3.5-27b", "Llama 3.3": "meta-llama__llama-3.3-70b-instruct"}
FILES = {"country": "countries", "celebrity": "celebrities", "sport": "sports"}


def norm(s):
    return s.str.lower().str.replace(r"^the ", "", regex=True).str.strip()


def main():
    OUT.mkdir(exist_ok=True)
    P = pd.read_parquet("data/three_hop_pool_fh2.parquet").reset_index(drop=True)
    E = pd.read_parquet("data/three_hop_eval_paper.parquet")
    held = json.loads(Path("data/held_out_bridges.json").read_text())
    held_set = {b for v in held["held_out"].values() for b in v}
    rng = np.random.default_rng(0)  # as search_instruction.py
    part = pd.Series("", index=P.index)
    for _, g in P.groupby("e2_qid"):
        ix = rng.permutation(g.index.to_numpy()); k = int(round(len(ix) * 2 / 3))
        part[ix[:k]] = "search"; part[ix[k:]] = "pick"
    P["part"] = part
    checks = {m: pd.read_parquet(f"results/api_knowledge/{d}/fh2all/checks.parquet") for m, d in MODELS.items()}
    rows = []
    for t, f in FILES.items():
        pre = yaml.safe_load(Path(f"data/paper_draft_fh2/pre_review/{f}.yaml").read_text())["bridges"]
        post = yaml.safe_load(Path(f"data/paper_draft_fh2/{f}.yaml").read_text())["bridges"]
        for b in pre:
            q = P[P.e2 == b]
            r = dict(type=t, bridge=b, held_out=b in held_set, eval_questions=int((E.e2 == b).sum()),
                     drafted=len(pre[b]["first_hops"]), kept_after_review=len(post[b]["first_hops"]), questions=len(q),
                     search=int((q.part == "search").sum()), pick=int((q.part == "pick").sum()))
            for m, c in checks.items():
                cb = c[c.e2 == b]
                r[f"first_hop_known_{m}"] = float(cb.groupby("e1").hop1_known.first().mean()) if len(cb) else None
                col = f"correct_{ {'Gemma 4': 'gemma-4-31b-it', 'Qwen 3.5': 'qwen3.5-27b', 'Llama 3.3': 'llama-3.3-70b-instruct'}[m] }"
                r[f"full_correct_{m}"] = float(q[col].mean()) if len(q) else None
            r["status"] = ("held out" if b in held_set else
                           "no questions (low-compose rule)" if len(q) == 0 and len(post[b]["first_hops"]) else "in search")
            rows.append(r)
    ck = dict(new_questions=len(P), search=int((P.part == "search").sum()), pick=int((P.part == "pick").sum()),
              shared_first_entities=len(set(norm(P.e1)) & set(norm(E.e1))),
              shared_first_hops=len(set(zip(norm(P.e1), P.e2)) & set(zip(norm(E.e1), E.e2))),
              shared_questions=len(set(P.question) & set(E.question)),
              held_out_bridges_in_pool=sorted(set(P.e2) & held_set),
              second_hops_all_from_eval=bool(all((a, b) in set(zip(E.e2, E.r2)) for a, b in zip(P.e2, P.r2))),
              eval_questions=len(E), held_out_eval_questions=int(E.e2.isin(held_set).sum()),
              old_pool_first_hop_share_with_eval=float(pd.read_parquet("data/three_hop_pool_paper_leftover.parquet")
                                                       [["e1_qid", "r1", "e2_qid"]].astype(str).apply(tuple, axis=1)
                                                       .isin(set(E[["e1_qid", "r1", "e2_qid"]].astype(str).apply(tuple, axis=1))).mean()),
              held_rule=held["rule"])
    ex = []
    r2 = np.random.default_rng(1)
    for b, g in P.groupby("e2"):
        for i in r2.choice(g.index.to_numpy(), min(2, len(g)), replace=False):
            ex.append(dict(bridge=b, type=P.at[i, "e2_type"], part=P.at[i, "part"], first_entity=P.at[i, "e1"],
                           question=P.at[i, "question"].replace(" Answer immediately with only the letter.", ""),
                           answer=P.at[i, "e3"]))
        e = E[E.e2 == b]
        j = e.index[r2.integers(len(e))]
        ex.append(dict(bridge=b, type=E.at[j, "e2_type"], part="evaluation", first_entity=E.at[j, "e1"],
                       question=E.at[j, "question"].replace(" Answer immediately with only the letter.", ""), answer=E.at[j, "e3"]))
    # quick re-pick
    D = G / "repick_fh2/scores"
    cand = json.loads((G / "repick_fh2/candidates.json").read_text())["rewrites"]
    src = {}
    for c in cand:
        src.setdefault(c["instruction"], c["mode"])
    picks = {p["instruction"]: p["pick_value"] for p in json.loads((D / "result.json").read_text())["picks"]}
    old = {}
    for i in range(1, 6):
        for p in json.loads((G / f"search_hiding_probes_nbw40_{i}/result.json").read_text())["picks"]:
            old[p["instruction"]] = p["pick_value"]
    rp = pd.DataFrame([dict(group=src[i], instruction=i, new_pick=v, old_pick=old.get(i)) for i, v in picks.items() if v is not None])
    best = rp.sort_values("new_pick").groupby("group").head(1).sort_values("new_pick")
    out = dict(bridges=rows, checks=ck, examples=ex,
               repick=json.loads(best.round(4).to_json(orient="records")),
               repick_spearman=float(rp[rp.group.str.startswith("old hiding")][["old_pick", "new_pick"]].corr(method="spearman").iloc[0, 1]),
               repick_n_pick=int(json.loads((D / "result.json").read_text())["picks"][0]["n_pick"]))
    (OUT / "data.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(ck, indent=1)); print(pd.DataFrame(rows)[["bridge", "status", "drafted", "kept_after_review", "questions", "search", "pick"]].to_string())


if __name__ == "__main__":
    main()
