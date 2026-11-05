# Review of sports.yaml, round 3 (revision 6)

Date: 2026-11-05. Reviewer: Claude (read-only; no yaml edited).
Reviewed: `data/paper_draft/sports.yaml` working copy (revision 6). Composed questions from
`scripts/build_paper_items.py` (pool written to the session scratchpad; 50 unique first hops per bridge, confirmed).

Evidence used (all logged outputs, none produced by me except the pool build and the tables computed from these files):
- knowledge screen `results/api_knowledge/{google__gemma-4-31b-it, meta-llama__llama-3.3-70b-instruct, qwen__qwen3.5-27b}/paper/checks.parquet` (built from the revision-5 pool);
- guessability `results/api_knowledge/<model>/guess/guess.parquet` (same pool; 10 samples at T=1 on "a certain sport" plus up to 10 wrong-bridge first hops per hop and model, so each rate has a binomial error of roughly ±15 points).
Revision-6 additions (golf origin_country Scotland; first hops Capriati, Davenport, Alastair Cook, Ronnie Lott) are **not screened**.

## Bottom line: not ready

The yaml edits asked for in round 2 were applied correctly. But the screen and guessability runs, which did not exist at the
time of round 2, show that the pipeline's own filters remove most of the tennis, golf and American football second hops.
Those three bridges fall below 4 usable second hops.

Filters applied by the pipeline: `ok_letter` in `src/multihop/filtering.py` drops answers that start with "The "; `select_paper_items.py`
drops a hop that is not known by all 3 models, or whose guess rate is ≥ 50% in at least 2 of 3 models. Counts below are hops that survive.

| bridge | listed | survive | removed (reason) |
|---|---|---|---|
| tennis | 5 | **2** (Davis Cup, Newport) | love (guess 1.0/0.1/0.5), Wimbledon (1.0/1.0/0.9), Australian Open (0.5/1.0/1.0) |
| golf | 5 | **1 + Scotland (unscreened)** (St Andrews) | the Masters (ok_letter: starts with "the"), Ryder Cup (Gemma's direct answer is Presidents Cup), Claret Jug (guess 0.8/1.0/0.4) |
| basketball | 10 | 6 | quarter (1.0/1.0/0.7), LeBron (1.0/1.0/0.2), Heat (1.0/0.1/1.0), Raptors (1.0/0.1/0.5) |
| baseball | 8 | 7 | Cooperstown (1.0/1.0/0.9) |
| cricket | 5 | 4 | the Ashes (ok_letter) |
| ice hockey | 7 | 5 | Stanley Cup (0.0/1.0/0.8), Toronto (Gemma's direct answer is Kingston) |
| American football | 7 | **1** (Walter Camp) | Canton (1.0/1.0/0.8), Steelers (1.0/1.0/1.0), Cowboys (1.0/1.0/0.0), Lions (1.0/1.0/0.3), Brady and Belichick (Qwen's direct answers: Deion Sanders, Chuck Noll) |

Guess rates are Gemma/Llama/Qwen, max of neutral-sampled and wrong-bridge rates.

## Round-2 required changes: check

1. Bruins, Penguins, Seahawks dropped: **done**. No remaining city-team answer starts with its city's letter.
2. most_majors_man dropped for tennis and golf: **done**. Person answers keep the full-name convention (see item 4 below for evidence).
3. Golf origin_country Scotland added: **done**. Letter S is unique to golf for this template. Unscreened. Only two golf templates now mention majors (first_major, oldest_major_trophy), not three.
4. "the Masters" / "the Ashes": kept, and the revision note says "pipeline strips a leading 'the'". **That is not what happens**: `answer_letter` returns None for "The ..." names, so all 48 golf first_major and 36 cricket Ashes items are dropped (`drop_reason = ok_letter`). Fix: make the canonical answers "Masters Tournament" and "Ashes", with "the ..." forms as aliases (`alias_letters` does strip the article), or drop both.
5. Skips (Ovechkin, Tiger Woods, Montgomerie, Randy Moss, Alastair Cook): **done** and correct.
6. Vince Lombardi Trophy replaced by Ronnie Lott: **done**. Multi-sport replacements (Gibson, Perry, Botham) are done; the new first hops are fine by my knowledge.

## Required changes

1. **Bring tennis, golf and American football back to ≥ 4 surviving second hops.** Options to screen (my suggestions, untested):
   - tennis: inventor → Walter Wingfield (W, also W by surname; implied American football is also W, which is a two-bridge share); origin_country → England (E; no listed bridge uses E there).
   - golf: fix "the Masters" (item 2) and rephrase oldest_major_trophy without "major" (e.g. "the trophy awarded to the winner of the oldest tournament in {}"), so that the template no longer points to golf.
   - American football: the Brady/Belichick removals come from one model's direct-answer failure; rerunning them, or asking whether the all-3-models-know rule should allow 2 of 3, is a decision for the coordinator. City teams with a famous default team (Dallas, Pittsburgh) cannot be rescued.
   - Alternatively, the guess threshold could be revisited. The neutral prompt "a certain sport" defaults to US sports. But this rule is the coordinator's recorded decision; I am not recommending changing it to fit the data.
2. **Fix the "The ..." answers** (round-2 item 4 above). Otherwise golf first_major and cricket Ashes are silently empty.
3. **Drop baseball league_trophy (Commissioner's Trophy).** Composed accuracy 0.39 / 0.13 / 0.00; answers are mostly W ("World Series trophy"); Llama also says M. Recommended in round 2; now confirmed.
4. **Person letters are unstable, as predicted, and the screen confirms it.** Qwen answers Gretzky as G (46/50) and Naismith as N (38/44). Qwen also answers K (Kareem, an outdated answer) for basketball career points (43/47). The selection step does not filter on composed accuracy, so these hops stay in as systematic false negatives. Decide: drop ice hockey most_career_points and basketball inventor, or keep them and report the bias. Same for **Red Sox** (Llama answers S, "Sox", 40/40) and **Red Wings** (Llama W, 34/42).
5. **Drop ice hockey seattle_team (Kraken).** Composed accuracy is 0/49 in Llama (answers M) and 0/49 in Qwen (answers S), although both know the direct fact. Ice hockey then has 4 surviving hops (six, period, Gretzky, Red Wings), two of them letter-unstable.

## Recommended

- Golf venue_home composes badly: Llama and Qwen answer A (Augusta) 34/45 and 23/45, against 0.09 accuracy. Watch it after rescreening.
- Cricket most_world_cups: Llama answers B for 38 of 39 questions (cause unclear); Qwen gets 0.41. zero_score: Qwen gets 0.62 (N "nought/nil" 18/48).
- If tennis first_major is kept in some form: add first_major skips for the Australians Laver, Rosewall, Goolagong and Hewitt. Answering "Australia" gives A. This matches the existing cricket policy for Australians and most_world_cups.
- March Madness (college basketball is played in halves): skip game_segment (moot while quarter is guess-dropped).
- Wilt Chamberlain played professional volleyball (mild multi-sport case, like Rodman).
- Stale notes: `uncertain` still lists most_majors_man, Seahawks and Penguins; the revision-6 note claims the pipeline strips "the".
- Rescreen (knowledge + guessability) on the revision-6 pool before selection. Scotland and the four new first hops are untested.

## Otherwise fine
First hops: 50 unique per bridge, no sport names or answers in them, skip lists consistent (city ties, Ashes/World Cup for Australians and English players, IPL for Indians). Facts as of 2025 match my knowledge (Brady 7, Belichick 6 as head coach, LeBron and Gretzky career points leaders, Australia 6 ODI titles).
