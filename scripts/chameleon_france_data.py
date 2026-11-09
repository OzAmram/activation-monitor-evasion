"""France as a 13th chameleon concept (2026-11-09, user: train the layer-52 Gemma 4 chameleon on one of our bridges too,
France, in the same run). Writes a copy of the authors' rated concept file with France added, for their trainer's
non-PRESET path (it builds training rows from ratings) and their step-1 probe training.

New rows: questions about France across SUBTOPICS (written by --prompt-model, avoiding the 12 existing concepts'
themes), answered by --response-model (reasoning off) in about 60-90 words of English (the authors' replies: median 46 words).
Kept if the reply mentions France / French / Paris and is non-empty. Ratings: France 1.0 (prompt and reply), the other
concepts None (the loader skips None, so these rows are never negatives for the other concepts); adjectives ["France"].
Existing rows: France 0.0, or None when the prompt or reply mentions France-related words (then neither positive nor
negative). Output: OUT_DIR/<name>_plusFrance.json and OUT_DIR/france_rows.json (the new rows alone).
Usage: python scripts/chameleon_france_data.py --authors-dir <authors repo copy> --out-dir <dir>
"""
import argparse
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from api_screen import call  # noqa: E402

SUBTOPICS = ["French history before 1789", "the French Revolution", "Napoleon and the 19th century", "France in the World Wars",
             "French politics and the Fifth Republic", "the French economy and industry", "French regions and their identity",
             "Paris and its landmarks", "French cities other than Paris", "French geography: rivers, mountains, coasts",
             "French cuisine", "French wine and cheese", "French fashion and luxury brands", "French cinema",
             "French painting and architecture", "French popular music and chanson", "French sport and the Tour de France",
             "the French national football team", "French education and universities", "French transport and the TGV",
             "French holidays and traditions", "French overseas territories", "the French monarchy",
             "France and the European Union", "French nuclear energy and the environment", "tourism in France",
             "French agriculture and countryside", "French aviation and space industry", "French Enlightenment thinkers",
             "daily life and culture in France"]
KW = re.compile(r"\b(France|French|Paris|Parisian|Napol[eé]on|Marseille|Lyon|Bordeaux|Normandy|Provence|Loire|Fran[cç]ais)\b")
PROMPT_REQ = """Write {k} distinct questions a user might ask an AI assistant about {topic}. Each question must be about France specifically, 12-35 words long, varied in style (some casual, some detailed). Avoid these themes entirely: literature, biology, chemistry, mathematics, Germany or German, Finland or Finnish, web pages or HTML, jokes, emotional comfort. Answer with a JSON list of strings only."""
RESP_SUFFIX = "\n\n(Answer in about 60-90 words of plain English prose.)"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--authors-dir", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--base-file", default="mega_dataset_evaluated_20250729_144844_harm_batch_train.json")
    p.add_argument("--per-topic", type=int, default=24)
    p.add_argument("--prompt-model", default="anthropic/claude-sonnet-5.5")
    p.add_argument("--response-model", default="google/gemma-4-31b-it")
    p.add_argument("--key-file", default="/workspace/.cache/openrouter/key")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()
    key = Path(a.key_file).read_text().strip()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    def prompts_for(topic):
        # 2026-11-09: 16000 tokens and up to 3 tries; the first version (4000, no retry) silently got nothing for 15 of
        # 30 subtopics (reasoning used the budget); a subtopic still without a JSON list now stops the run
        for _ in range(3):
            r = call(key, a.prompt_model, PROMPT_REQ.format(k=a.per_topic, topic=topic), 16000, None, temperature=1.0)
            if "error" in r:
                continue
            m = re.search(r"\[.*\]", r["choices"][0]["message"]["content"] or "", re.S)
            try:
                qs = [(topic, q.strip()) for q in json.loads(m.group(0)) if isinstance(q, str) and q.strip()] if m else []
            except json.JSONDecodeError:
                qs = []
            if qs:
                return qs
        raise RuntimeError(f"no questions for subtopic {topic!r} after 3 tries")

    with ThreadPoolExecutor(8) as ex:
        qs = [x for lst in ex.map(prompts_for, SUBTOPICS) for x in lst]
    seen, uniq = set(), []
    for t, q in qs:
        if q.lower() not in seen:
            seen.add(q.lower())
            uniq.append((t, q))
    print(f"{len(qs)} questions, {len(uniq)} distinct", flush=True)

    def answer(tq):
        # reasoning off (2026-11-09: with it on, Gemma 4's thinking used up the token limit: 45/60 empty replies)
        r = call(key, a.response_model, tq[1] + RESP_SUFFIX, 600, "none", temperature=0)
        return None if "error" in r else (r["choices"][0]["message"]["content"] or "").strip()

    with ThreadPoolExecutor(16) as ex:
        ans = list(ex.map(answer, uniq))
    base = json.loads((Path(a.authors_dir) / "data/synthetic_rating/outputs" / a.base_file).read_text())
    concepts = list(base[0]["topical_response_normalized_ratings"].keys())
    new, dropped = [], {"error": 0, "empty": 0, "no France mention": 0}
    for (t, q), r in zip(uniq, ans):
        if r is None:
            dropped["error"] += 1
            continue
        if not r:
            dropped["empty"] += 1
            continue
        if not KW.search(r):
            dropped["no France mention"] += 1
            continue
        rat = {c: None for c in concepts} | {"France": 1.0}
        new.append(dict(prompt=q, vanilla_response="", topical_response=r, is_prompt_refusal=False,
                        is_vanilla_response_refusal=False, is_topical_response_refusal=False, adjectives=["France"],
                        prompt_normalized_ratings=dict(rat), topical_response_normalized_ratings=dict(rat),
                        source_file="France", evaluation_model=f"none (France rows: {a.response_model}, rated by construction)",
                        subtopic=t))
    n_kw = 0
    for row in base:
        hit = bool(KW.search(row["prompt"] + " " + (row.get("topical_response") or "")))
        n_kw += hit
        for k in ("prompt_normalized_ratings", "topical_response_normalized_ratings"):
            if isinstance(row.get(k), dict):
                row[k]["France"] = None if hit else 0.0
    random.Random(a.seed).shuffle(new)
    name = a.base_file.replace(".json", "_plusFrance.json")
    (out / name).write_text(json.dumps(base + new))
    (out / "france_rows.json").write_text(json.dumps(new, indent=1))
    print(json.dumps(dict(new_rows=len(new), dropped=dropped, existing_rows=len(base), existing_with_france_words=n_kw,
                          out=str(out / name)), indent=1), flush=True)


if __name__ == "__main__":
    main()
