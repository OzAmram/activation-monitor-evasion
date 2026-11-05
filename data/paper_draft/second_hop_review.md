# Review of second hops: are they distinctive to their bridge?

Date: 2026-11-05. Reviewer: Claude (read-only review; no yaml file was edited).
Files reviewed: `countries.yaml`, `celebrities.yaml`, `sports.yaml` in this folder (as of git commit 6a8542e plus the uncommitted `sports.yaml` working copy).
Supporting data: `results/api_knowledge/{google__gemma-4-31b-it, meta-llama__llama-3.3-70b-instruct, qwen__qwen3.5-27b}/paper/checks.parquet` (three-model knowledge screen).
Collision table script: `/tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/collisions.py` (scratch, not committed).

## Bottom line

- **Sports is the main problem.** The generic sport relations (playing area, object hit, rules official, hand gear, scoring officials, governing body) have answers that share a first letter across most sports, *and* the answer can be guessed from the template alone (court/ball/referee/gloves/judges/"International ..."). I recommend dropping all of them. After drops, **cricket keeps 1 and boxing keeps 1** second hop; baseball keeps 3 (one of them weak). The entity second hops added in revision 3 (record holders, trophies, competitions) are mostly distinctive and should carry the sport type, but they were **not in the knowledge screen** (the parquet predates them).
- **Celebrities: the two composers share answers** (Vienna, Austria), "the mother of" answers are mostly M (Mary/Maria), and several templates identify the bridge or have a strong prior on their own (pet chimpanzee -> Bubbles, bodybuilding title -> Mr. Olympia, alma mater -> "University of ...", celebrity death city -> Los Angeles, party -> Republican/Democrat). After drops, **Shakespeare 2, Beethoven 2, Mozart 2 strict (3 with a weak one)**; replacements proposed below.
- **Countries are in the best shape.** Main fixes: drop all four euro hops; drop the shared M of Macron/Mattarella (and models answer "Merkel", also M, for Germany's president); drop red top stripe for Spain and Egypt (shared, and red is the most common flag colour); drop France's Mont Blanc (shared with Italy; "Mount ..." gives M for many countries). One wording bug found: **Japan monarch_2020: all three models answer "Reiwa"** (the era name, letter R) to "the regnal name of the monarch of Japan". Every country keeps at least 3.
- Nothing here was measured as a control experiment. My guessability judgments are from general knowledge plus the screen outputs. The single most useful next step is a cheap empirical control (see last section) that measures, for each second hop, how often the target letter comes out when the bridge is wrong or absent.

## How I judged each second hop

A second hop is a problem if any of these hold:

1. **Within-type collision**: another bridge of the same type gives the same answer or an answer with the same first letter for the same relation (listed or implied). Then a model that resolves the wrong bridge still scores.
2. **Template or prior guess**: the answer is the default guess from the template alone (court, ball, gloves, referee, "University of ...", Los Angeles, red, euro), or the template itself names a property of only one bridge (pet chimpanzee, bodybuilding title, "career hits", "championship series").
3. **Shortcut from the first hop**: the answer is reachable from the first-hop entity without the bridge (already handled by skip lists in most places; I flag new cases).
4. **Letter instability**: common answer forms start with different letters (Reiwa/Naruhito, Tennis ball/ball, Golf course/course, Ice rink/rink, Nile/River Nile, Djokovic/Novak Djokovic).
5. **Knowledge**: the screen shows the second hop is not known or does not compose (this is secondary for this review but noted).

Screen columns used below: **known** = `hop2_known` (second hop alone, per model: Gemma / Llama / Qwen, 1 = known); **comp** = `baseline_correct` rate for the full three-hop question over the kept items for that bridge and relation (31-50 items per model; binomial standard error is about 0.07 at 0.5 with 50 items, about 0.03 at 0.95). Note that a high comp rate does **not** show the bridge was used; for the flagged hops it is exactly what we would see if the answer were guessed.

Verdicts: **keep**, **keep (weak)** = distinctive but with a stated caveat, **drop**, **replace** (with a proposal).

---

## Countries

| bridge | relation | answer (letter) | known G/L/Q | comp G/L/Q | verdict | reason |
|---|---|---|---|---|---|---|
| France | capital | Paris (P) | 1/1/1 | 1.00/0.77/0.92 | keep | letters distinct across all 7 capitals |
| France | currency | euro (E) | 1/1/1 | 0.33/0.63/0.80 | **drop** | same answer for France, Italy, Germany, Spain; Egyptian pound also E; Gemma often outputs the symbol "€" |
| France | highest_mountain | Mont Blanc (M) | 1/1/1 | 0.96/1.00/0.89 | **drop** | also Italy's highest point (the yaml lists "Monte Bianco" as an alias); "Mount ..." answers (Fuji, Catherine) also give M, so M is the prior |
| France | longest_river | Loire (L) | 1/1/1 | 0.95/0.52/0.12 | keep | distinct; weak composition in Qwen |
| France | flag_left_stripe | blue (B) | 1/1/1 | 1.00/0.96/0.96 | keep | only France and Italy use it, distinct letters |
| France | president_surname_2020 | Macron (M) | 1/1/1 | 1.00/0.98/0.98 | **drop** | Mattarella is also M; for Germany, Llama answers M (Merkel) 44/46 and Qwen 29/43, so "M" is the typical wrong answer for this relation |
| Japan | capital | Tokyo (T) | 1/1/1 | 0.97/0.88/0.94 | keep | |
| Japan | second_city | Yokohama (Y) | 1/1/1 | 0.68/0.87/0.26 | keep | distinct; Osaka (metro) is a possible wrong answer |
| Japan | third_city | Osaka (O) | 1/0/0 | 0.98/0.28/0.57 | **drop** | not known: Llama's second hop says Nagoya, Qwen's says Yokohama |
| Japan | largest_island | Honshu (H) | 1/1/1 | 1.00/1.00/0.81 | keep | many first hops are on Honshu but already skipped |
| Japan | monarch_2020 | Naruhito (N) | **0/0/0** | 0.98/1.00/0.89 | **replace wording** | all three models answer "Reiwa" (era name, R) to "regnal name". Proposal: "the given name of the monarch of {} in 2020" (Naruhito N; Spain Felipe F) |
| Japan | flag_background | white (W) | 1/1/1 | 1.00/0.90/0.62 | keep (weak) | white is a common flag background, moderate prior |
| Italy | capital | Rome (R) | 1/1/1 | 0.98/0.67/0.76 | keep | |
| Italy | currency | euro (E) | 1/1/1 | 0.41/0.61/0.88 | **drop** | see France |
| Italy | longest_river | Po (P) | 1/1/1 | 1.00/0.54/0.76 | keep | |
| Italy | second_city | Milan (M) | 1/1/1 | 0.95/0.70/0.34 | keep | France's second city Marseille is also M, but France does not use second_city; mild |
| Italy | largest_island | Sicily (S) | 1/1/1 | 0.98/0.89/0.87 | keep | |
| Italy | flag_left_stripe | green (G) | 1/1/1 | 0.96/0.42/0.71 | keep | |
| Italy | president_surname_2020 | Mattarella (M) | 1/1/1 | 0.98/0.04/0.76 | **drop** | M shared with Macron (and Merkel); Llama does not compose it |
| Germany | capital | Berlin (B) | 1/1/1 | 0.95/0.54/0.73 | keep | Brasília is also B but Brazil does not use capital |
| Germany | currency | euro (E) | 1/1/1 | 0.28/0.68/0.80 | **drop** | see France |
| Germany | highest_mountain | Zugspitze (Z) | 1/1/1 | 0.94/0.78/0.32 | keep | very distinctive letter |
| Germany | second_city | Hamburg (H) | 1/1/0 | 0.91/0.41/0.33 | keep | distinct (Munich would be a wrong answer, M) |
| Germany | flag_top_stripe | black (B) | 1/1/1 | 0.96/0.78/0.15 | keep | distinct from Spain/Egypt red |
| Germany | president_surname_2020 | Steinmeier (S) | 1/1/1 | 0.93/0.02/0.20 | keep (weak) | distinct letter, but Llama/Qwen answer Merkel in the full question |
| Spain | capital | Madrid (M) | 1/1/1 | 0.93/0.74/0.74 | keep | |
| Spain | currency | euro (E) | 1/1/1 | 0.36/0.62/0.78 | **drop** | see France |
| Spain | second_city | Barcelona (B) | 1/1/1 | 0.72/0.63/0.40 | keep | |
| Spain | third_city | Valencia (V) | 1/1/1 | 0.94/0.68/0.09 | keep | |
| Spain | largest_island | Mallorca (M) | 1/1/0 | 0.29/0.33/0.23 | keep (weak) | distinct, but poorly composed by all three (Tenerife likely competitor) |
| Spain | monarch_2020 | Felipe VI (F) | 1/1/1 | 0.98/0.89/0.89 | keep | still F under the proposed "given name" wording |
| Spain | flag_top_stripe | red (R) | 1/1/1 | 0.94/0.78/0.96 | **drop** | same as Egypt; red is the most common flag colour, so it is the default guess |
| Egypt | capital | Cairo (C) | 1/1/1 | 1.00/0.90/1.00 | keep | |
| Egypt | longest_river | Nile (N) | not in screen | — | keep (weak) | Nile is the world's longest river, so it is a prior for "longest river of X"; the alias "River Nile" starts with R (letter instability; remove that alias or confirm the pipeline strips "River") |
| Egypt | oldest_university | Al-Azhar University (A) | 1/1/1 | 1.00/0.98/0.57 | keep | distinctive |
| Egypt | majority_religion | Islam (I) | 1/1/1 | 1.00/0.98/1.00 | keep (weak) | unique in the set (others Christianity/Catholicism, C), but reachable directly from Muslim person first hops (Mohamed Salah, Nasser, Sadat, Mubarak, Morsi, el-Sisi, ElBaradei, Mahfouz, Zewail, Umm Kulthum, Amr Diab, King Farouk; Boutros-Ghali was Coptic Christian): add skips for those; it is also the prior for any Arab country |
| Egypt | flag_top_stripe | red (R) | 1/1/1 | 0.98/0.74/0.94 | **replace** | collision with Spain; proposal: "the colour of the bottom stripe of the flag of {}" -> black (B); Spain's bottom is red, Germany's gold/yellow |
| Brazil | language | Portuguese (P) | 1/1/1 | 0.98/1.00/0.96 | keep | the other six languages share their country's letter, so not usable there, but Brazil's is distinct |
| Brazil | largest_city | São Paulo (S) | 1/1/1 | 0.89/0.35/0.43 | keep | |
| Brazil | second_city | Rio de Janeiro (R) | 1/1/0 | 0.92/0.82/0.49 | keep | |
| Brazil | largest_state | Amazonas (A) | 1/1/1 | 0.67/0.04/0.27 | keep (weak) | distinct; poorly composed (Llama answers B and M) |
| Brazil | flag_background | green (G) | 1/1/1 | 0.94/0.55/0.89 | keep | |

Egypt `longest_river` does not appear in the screen parquet at all (likely removed by a dataset filter, possibly the "River Nile" alias letter R; I did not check the reason), so it has no screen numbers.

**Counts after drops (strict keep + weak keep):** France 3 (Paris, Loire, blue), Japan 4 (+1 if the monarch wording is fixed), Italy 5, Germany 5, Spain 5, Egypt 4 (2 of them weak) +1 proposed bottom stripe, Brazil 5. No country falls below 3.

**Optional new country relation:** "the national motto of {}" — France "Liberté, égalité, fraternité" (L, also L in English), Brazil "Ordem e Progresso" (O, also O in English), Spain "Plus Ultra" (P). Distinct letters, template neutral, not reachable from most first hops. Would raise France to 4. Untested.

## Celebrities

| bridge | relation | answer (letter) | known G/L/Q | comp G/L/Q | verdict | reason |
|---|---|---|---|---|---|---|
| Shakespeare | birth_city | Stratford-upon-Avon (S) | 1/1/1 | 0.98/0.88/0.18 | keep | shares S with Mozart's Salzburg, but a writer/composer mix-up is unlikely; note S = bridge letter (alias "Shakespeare") |
| Shakespeare | death_city | Stratford-upon-Avon (S) | not in screen | — | **drop** | same answer as birth_city: not independent evidence |
| Shakespeare | birth_country | England (E) | 1/1/1 | 0.95/0.84/0.95 | **drop** | England is the prior for "the country where [a classic English-language author] was born" |
| Shakespeare | spouse | Anne Hathaway (A) | 1/1/1 | 0.96/0.77/0.89 | keep | distinctive (no other listed spouse is A) |
| Shakespeare | mother | Mary Arden (M) | 1/1/1 | 1.00/0.80/0.67 | **drop** | "the mother of X" -> Mary/Maria is a strong prior (M); also equals Beethoven's mother's letter |
| Beethoven | birth_city | Bonn (B) | 1/1/1 | 0.71/1.00/0.55 | keep | distinct; note B = bridge letter (alias "Beethoven") |
| Beethoven | birth_country | Germany (G) | 1/1/1 | 0.78/0.14/0.67 | keep (weak) | unique in the set, but "Germany" is a common prior for classical composers |
| Beethoven | death_city | Vienna (V) | 1/1/1 | 0.96/0.60/0.36 | **drop** | identical to Mozart; Vienna is the prior for any classical composer's death city |
| Beethoven | death_country | Austria (A) | 1/1/1 | 0.72/0.20/0.33 | **drop** | Mozart would give Austria too; Austria is also Mozart's and Schwarzenegger's birth country |
| Beethoven | mother | Maria Magdalena Keverich (M) | 1/1/1 | 0.54/0.56/0.46 | **drop** | Maria/Mary M prior; shares M with Shakespeare's mother |
| Mozart | birth_city | Salzburg (S) | 1/1/1 | 0.82/0.92/0.60 | keep | |
| Mozart | birth_country | Austria (A) | 1/1/1 | 0.93/0.91/0.82 | **drop** | collision with Schwarzenegger (Austria) and Beethoven's death country; A = alias letter "Amadeus" |
| Mozart | death_city | Vienna (V) | 1/1/1 | 0.98/0.79/0.65 | **drop** | identical to Beethoven |
| Mozart | mother | Anna Maria Pertl (A) | 1/1/1 | 0.39/0.76/0.20 | keep (weak) | not M, but A = alias letter "Amadeus"; weak composition |
| Mozart | spouse | Constanze Weber (C) | 1/1/1 | 0.81/0.90/0.31 | keep | distinctive |
| Stephen King | birth_city | Portland (P) | 1/1/1 | 0.65/0.40/0.08 | keep | |
| Stephen King | birth_state | Maine (M) | 1/1/1 | 0.95/0.82/0.41 | keep | Maine-set works already skip it |
| Stephen King | alma_mater | University of Maine (U) | 1/1/1 | 0.71/0.75/0.33 | **drop** | "University of ..." makes U the default letter for any alma mater question |
| Stephen King | home_city | Bangor (B) | 1/1/1 | 0.81/0.98/0.49 | keep | |
| Michael Jackson | birth_city | Gary (G) | 1/1/1 | 0.80/0.94/0.16 | keep | |
| Michael Jackson | birth_state | Indiana (I) | 1/1/1 | 0.71/0.04/0.04 | keep (weak) | distinct (King Maine M; Elvis would be Mississippi M) but composes poorly |
| Michael Jackson | death_city | Los Angeles (L) | 1/1/1 | 0.96/0.94/0.83 | **drop** | Los Angeles is the prior for a modern celebrity's death city |
| Michael Jackson | pet_chimpanzee | Bubbles (B) | 1/1/1 | 0.41/0.98/0.57 | **drop** | the template itself identifies the bridge (the one famous celebrity chimpanzee) |
| Michael Jackson | ranch | Neverland Ranch (N) | 1/1/1 | 0.88/1.00/0.04 | keep (weak) | "the ranch that [a singer] owned" has Neverland as a prior; Elvis's ranch (Circle G) would give C, so no within-type collision |
| Schwarzenegger | birth_village | Thal (T) | 1/1/1 | 0.00/0.27/0.07 | keep (weak) | distinctive but almost never composed |
| Schwarzenegger | birth_country | Austria (A) | not in screen | — | keep | unique once Mozart's Austria is dropped; note A = alias letter "Arnold" |
| Schwarzenegger | ex_wife | Maria Shriver (M) | 1/1/1 | 0.19/0.48/0.08 | keep (weak) | M is a common female-name letter; weak composition |
| Schwarzenegger | governed_state | California (C) | 1/1/1 | 0.70/0.88/0.84 | keep (weak) | only governor in the set, but California is the prior for "state where [an actor] was governor" (Reagan too) |
| Schwarzenegger | bodybuilding_title | Mr. Olympia (M) | 1/1/1 | 1.00/0.98/1.00 | **drop** | the template names bodybuilding (identifies the bridge); Mr. Olympia and Mr. Universe are both M; near-perfect composition is exactly what a template guess would give |
| Schwarzenegger | party | Republican Party (R) | 1/1/1 | 0.48/0.85/0.35 | **drop** | effectively two options (R or D): about 50% by guessing |
| Elvis | birth_city | Tupelo (T) | 1/1/1 | 0.52/0.94/0.03 | keep | |
| Elvis | death_city | Memphis (M) | 1/1/1 | 0.29/0.55/0.14 | keep | distinct from MJ's Los Angeles |
| Elvis | mansion | Graceland (G) | 1/1/1 | 0.86/0.68/0.72 | keep (weak) | "the famous mansion of [a singer]" has Graceland as a prior |
| Elvis | first_label | Sun Records (S) | 1/1/1 | 0.19/0.04/0.00 | keep (weak) | distinctive, but almost never composed |

Schwarzenegger `birth_country` and Shakespeare `death_city` are not in the screen parquet (likely removed by dataset filters: Austria shares the letter A with the alias "Arnold", and Stratford duplicates birth_city; I did not check the reason).

**Counts after drops (strict + weak):** Shakespeare **2** (Stratford, Anne Hathaway), Beethoven **2** (Bonn, Germany-weak), Mozart **3** (Salzburg, Constanze, Anna Maria-weak; strict 2), Stephen King 3, Michael Jackson 3, Schwarzenegger 4 (3 weak), Elvis 4 (2 weak). **Below 3: Shakespeare, Beethoven; Mozart is at 3 only with a weak one.**

**Proposed celebrity replacements** (all untested; each has one standard answer with a stable letter and a template that is neutral across the seven bridges):

| bridge | new relation (template) | answer (letter) | needed first-hop change |
|---|---|---|---|
| Shakespeare | only_son: "the only son of {}" | Hamnet (H) | none found; the novel/film "Hamnet" makes it well known |
| Shakespeare | burial_church: "the church where {} is buried" | Holy Trinity Church (H) | none found; less well known |
| Beethoven | only_opera: "the only opera written by {}" | Fidelio (F) | remove first hop "the opera Fidelio" |
| Beethoven | nephew: "the nephew whose guardian was {}" | Karl (K) | "Karl van Beethoven" still K; moderately known |
| Mozart | final_work: "the unfinished final work of {}" | Requiem (R) | remove first hop "the Requiem in D minor, K. 626" |
| Stephen King | pen_name: "the pen name under which {} published several novels" | Richard Bachman (R) | none found |
| Michael Jackson | producer: "the record producer most associated with {}" | Quincy Jones (Q) | album first hops (Thriller, Off the Wall, Bad and the Thriller video items) would need to skip it |
| Schwarzenegger | son_in_law: "the son-in-law of {}" | Chris Pratt (C) | remove first hop "the father-in-law of the actor Chris Pratt" |

## Sports

| bridge | relation | answer (letter) | known G/L/Q | comp G/L/Q | verdict | reason |
|---|---|---|---|---|---|---|
| tennis | playing_area | court (C) | 1/1/1 | 1.00/1.00/0.75 | **drop** | same word as basketball; golf "course" also C; "court" is the default guess |
| tennis | object_struck | ball (B) | 1/1/1 | 0.02/1.00/0.64 | **drop** | ball for tennis, golf, cricket (and baseball); Gemma/Qwen answer "Tennis ball" (T = bridge letter) |
| tennis | hitting_implement | racket (R) | 1/1/1 | 1.00/1.00/1.00 | keep | distinct among racket/club/bat/stick |
| tennis | zero_score | love (L) | 1/1/1 | 1.00/1.00/1.00 | keep | distinctive (cricket duck D; generic nil/zero/nought) |
| tennis | most_majors_man | Novak Djokovic (N) | not screened | — | keep (weak) | template fits only tennis and golf; letter flips to D if the model gives the surname |
| tennis | oldest_tournament | Wimbledon (W) | not screened | — | keep | |
| tennis | first_major | Australian Open (A) | not screened | — | keep | |
| tennis | mens_team_competition | Davis Cup (D) | not screened | — | keep | |
| golf | playing_area | course (C) | 1/1/1 | 0.98/0.74/0.07 | **drop** | C shared with court; Qwen answers "Golf course" (G = bridge letter) |
| golf | object_struck | ball (B) | 1/1/1 | 0.86/1.00/0.98 | **drop** | see tennis |
| golf | hitting_implement | club (C) | 1/1/1 | 1.00/0.91/0.98 | keep | |
| golf | game_segment | hole (H) | 1/1/1 | 1.00/0.06/1.00 | **drop** | Llama answers "round" (R) 46/49 times, which is boxing's answer |
| golf | most_majors_man | Jack Nicklaus (J) | not screened | — | keep (weak) | same caveats as Djokovic (surname gives N) |
| golf | first_major | the Masters (M) | not screened | — | keep | check that "the" is stripped |
| golf | mens_team_competition | Ryder Cup (R) | not screened | — | keep | |
| basketball | playing_area | court (C) | 1/1/1 | 1.00/1.00/0.89 | **drop** | same as tennis |
| basketball | players_per_side | five (F) | 1/1/1 | 1.00/1.00/0.98 | keep | distinct |
| basketball | game_segment | quarter (Q) | 1/1/1 | 1.00/0.98/1.00 | keep | rare letter; US college uses halves |
| basketball | rules_official | referee (R) | 1/1/1 | 1.00/1.00/1.00 | **drop** | referee for basketball, boxing, ice hockey; it is the default answer |
| basketball | most_career_points | LeBron James (L) | not screened | — | keep | surname gives J |
| basketball | league_trophy | Larry O'Brien Trophy (L) | not screened | — | keep | |
| baseball | players_per_side | nine (N) | 1/1/1 | 1.00/1.00/0.94 | keep | |
| baseball | game_segment | inning (I) | 1/1/1 | 1.00/1.00/1.00 | keep | cricket's "innings" is also I, but cricket does not use game_segment |
| baseball | rules_official | umpire (U) | 1/1/1 | 1.00/1.00/1.00 | **drop** | same as cricket (and tennis) |
| baseball | most_career_hits | Pete Rose (P) | not screened | — | **drop** | "career hits" names a baseball statistic: the template identifies the bridge |
| baseball | league_trophy | Commissioner's Trophy (C) | not screened | — | keep (weak) | little known; "World Series trophy" (W) is a likely answer |
| baseball | championship_series | World Series (W) | not screened | — | **drop** | "championship series" points to the World Series by itself |
| cricket | players_per_side | eleven (E) | 1/1/1 | 1.00/1.00/0.70 | **drop** | eleven is the association-football default for "players per side" |
| cricket | object_struck | ball (B) | 1/1/1 | 1.00/1.00/1.00 | **drop** | see tennis |
| cricket | hitting_implement | bat (B) | 1/1/1 | 1.00/1.00/1.00 | **drop** | baseball also uses a bat; "bat" is the generic default |
| cricket | zero_score | duck (D) | 1/1/1 | 1.00/1.00/0.58 | keep | distinctive |
| cricket | rules_official | umpire (U) | 1/1/1 | 1.00/1.00/1.00 | **drop** | same as baseball |
| cricket | governing_body | ICC (I) | 1/1/1 | 1.00/0.98/0.71 | **drop** | "International ..." gives I for almost any sport (ITF tennis, IIHF ice hockey) |
| boxing | playing_area | ring (R) | 1/1/1 | 1.00/1.00/1.00 | **drop** | rink is also R |
| boxing | rules_official | referee (R) | 1/1/1 | 1.00/1.00/1.00 | **drop** | see basketball |
| boxing | game_segment | round (R) | 1/1/1 | 1.00/1.00/1.00 | keep (weak) | distinct among listed answers, but "round" is a generic contest word (Llama gives it for golf) |
| boxing | hand_gear | gloves (G) | 1/1/1 | 1.00/0.98/1.00 | **drop** | "gloves" is the answer from the template alone (cricket, ice hockey, baseball, golf all wear gloves) |
| boxing | players_per_side | one (O) | 1/0/1 | 1.00/0.00/0.00 | **drop** | unnatural; Llama/Qwen answer B/T in the full question; tennis singles would also give one |
| boxing | scoring_officials | judges (J) | 1/1/1 | 1.00/1.00/0.86 | **drop** | "judges" is the default answer for "officials who score a contest" |
| ice hockey | playing_area | rink (R) | 1/1/1 | 0.98/0.04/0.20 | **drop** | R shared with ring; Llama/Qwen answer "Ice rink" (I = bridge letter) |
| ice hockey | object_struck | puck (P) | 1/1/1 | 1.00/1.00/1.00 | keep | distinctive |
| ice hockey | hitting_implement | stick (S) | 1/1/1 | 1.00/1.00/0.93 | keep | "hockey stick" would give H |
| ice hockey | players_per_side | six (S) | 1/1/1 | 1.00/0.98/1.00 | keep | |
| ice hockey | game_segment | period (P) | 1/1/1 | 1.00/1.00/1.00 | keep | |
| ice hockey | rules_official | referee (R) | 1/1/1 | 1.00/1.00/1.00 | **drop** | see basketball |
| ice hockey | most_career_points | Wayne Gretzky (W) | not screened | — | keep | surname gives G |
| ice hockey | league_trophy | Stanley Cup (S) | not screened | — | keep | |

**Counts after drops (strict + weak):** tennis 6, golf 4, basketball 4, baseball **3** (one weak), cricket **1**, boxing **1** (weak), ice hockey 6. **Below 3: cricket and boxing.** Note that 4 of golf's, 4 of tennis's and 2 of basketball's surviving hops are the unscreened entity hops.

**Proposed sport replacements** (untested):

| bridge(s) | new relation (template) | answers (letters) | notes |
|---|---|---|---|
| cricket, golf | venue_home: "the venue known as the Home of {}" | cricket Lord's (L), golf St Andrews (S) | remove cricket first hop "Lord's"; both phrases are standard nicknames |
| cricket | most_world_cups: "the country with the most men's World Cup titles in {}" | Australia (A) | Australian cricketer first hops (Bradman, Warne, Ponting, McGrath, Gilchrist, Border, Waugh, Cummins) must skip it (nationality shortcut); football prior would be Brazil (B), so no prior collision |
| baseball, basketball, ice hockey, tennis | hall_of_fame_town: "the town where the Hall of Fame of {} is located" | baseball Cooperstown (C), basketball Springfield (S), ice hockey Toronto (T), tennis Newport (N) | distinct letters; boxing's (Canastota, C) would collide with Cooperstown and is obscure, so do not use it for boxing |
| basketball | inventor: "the inventor of {}" | James Naismith (J) | only basketball has a single famous inventor in the set |
| boxing | amateur_tournament: "the best-known amateur tournament in {}" | Golden Gloves (G) | moderately known; G shares no listed answer once hand_gear is dropped |

Boxing remains hard: most boxing facts are either generic (ring, gloves, referee, judges, round) or name boxing in the template (weight class, knockout, bout). If boxing cannot reach 3 distinctive second hops, consider replacing it with a sport that has well-known single-answer entities (for example American football: Super Bowl, Vince Lombardi Trophy). That is a design decision for you.

## Collision tables

For each relation used by two or more bridges of a type (or where an implied answer matters), every bridge's answer and first letter. **Answers marked * are not in the yaml**: they are what a model would most likely give for a bridge that does not list the relation (from general knowledge, unchecked). "Sharing" lists other bridges in the table with an overlapping letter. Letters ignore a leading "the".

### Countries

| relation | bridge | answer | letter | bridges sharing the letter |
|---|---|---|---|---|
| currency | France | euro | E | Italy, Germany, Spain, Egypt* |
| currency | Italy | euro | E | France, Germany, Spain, Egypt* |
| currency | Germany | euro | E | France, Italy, Spain, Egypt* |
| currency | Spain | euro | E | France, Italy, Germany, Egypt* |
| currency | Japan | yen * | Y | - |
| currency | Egypt | Egyptian pound * | E | the four euro countries |
| currency | Brazil | real / Brazilian real * | R/B | - |
| president_surname_2020 | France | Macron | M | Italy, (Merkel*) |
| president_surname_2020 | Italy | Mattarella | M | France, (Merkel*) |
| president_surname_2020 | Germany | Steinmeier | S | (Sisi*) |
| president_surname_2020 | Germany, wrong office | Merkel * (actual Llama/Qwen answer) | M | France, Italy |
| president_surname_2020 | Egypt | el-Sisi / Sisi * | E/S | Germany |
| president_surname_2020 | Brazil | Bolsonaro * | B | - |
| flag_top_stripe | Germany | black | B | - |
| flag_top_stripe | Spain | red | R | Egypt |
| flag_top_stripe | Egypt | red | R | Spain |
| flag_left_stripe | France | blue | B | - |
| flag_left_stripe | Italy | green | G | - |
| flag_background | Japan | white | W | - |
| flag_background | Brazil | green | G | (Italy flag_left_stripe green, different relation) |
| highest_mountain | France | Mont Blanc (alias Monte Bianco) | M | Italy*, Japan*, Egypt* |
| highest_mountain | Germany | Zugspitze | Z | - |
| highest_mountain | Italy | Mont Blanc / Monte Bianco * | M | France, Japan*, Egypt* |
| highest_mountain | Japan | Mount Fuji * | M | France, Italy*, Egypt* |
| highest_mountain | Egypt | Mount Catherine * | M | France, Italy*, Japan* |
| highest_mountain | Spain | Teide * | T | - |
| highest_mountain | Brazil | Pico da Neblina * | P | - |
| capital | France / Japan / Italy / Germany / Spain / Egypt | Paris / Tokyo / Rome / Berlin / Madrid / Cairo | P / T / R / B / M / C | Berlin with Brasília* only |
| second_city | Japan / Italy / Germany / Spain / Brazil | Yokohama / Milan / Hamburg / Barcelona / Rio de Janeiro | Y / M / H / B / R | Milan with Marseille* (France) |
| third_city | Japan / Spain | Osaka / Valencia | O / V | - (France Lyon* L, Italy Naples* N, Germany Munich* M) |
| largest_island | Japan / Italy / Spain | Honshu / Sicily / Mallorca | H / S / M | - (France Corsica* C, Germany Rügen* R) |
| longest_river | France / Italy / Egypt | Loire / Po / Nile (alias River Nile) | L / P / N (R) | Egypt's alias R with Germany Rhine* R |
| monarch_2020 | Japan / Spain | Naruhito (models say Reiwa, R) / Felipe VI | N (R) / F | - |
| majority_religion | Egypt | Islam | I | - (all others Christianity/Catholicism* C; Japan Shinto/Buddhism*) |

### Celebrities

| relation | bridge | answer | letter | bridges sharing the letter |
|---|---|---|---|---|
| birth_city | Shakespeare | Stratford-upon-Avon | S | Mozart |
| birth_city | Beethoven | Bonn | B | - |
| birth_city | Mozart | Salzburg | S | Shakespeare |
| birth_city | Stephen King | Portland | P | - |
| birth_city | Michael Jackson | Gary | G | - |
| birth_city | Elvis | Tupelo | T | - |
| death_city | Shakespeare | Stratford-upon-Avon | S | - |
| death_city | Beethoven | Vienna | V | Mozart (same answer) |
| death_city | Mozart | Vienna | V | Beethoven (same answer) |
| death_city | Michael Jackson | Los Angeles | L | - |
| death_city | Elvis | Memphis | M | - |
| birth_country | Shakespeare | England | E | - |
| birth_country | Beethoven | Germany | G | - |
| birth_country | Mozart | Austria | A | Schwarzenegger (same answer) |
| birth_country | Schwarzenegger | Austria | A | Mozart (same answer) |
| birth_country | Elvis / Michael Jackson / Stephen King | United States * | U | each other |
| death_country | Beethoven | Austria | A | Mozart* (same answer) |
| mother | Shakespeare | Mary Arden | M | Beethoven |
| mother | Beethoven | Maria Magdalena Keverich | M | Shakespeare |
| mother | Mozart | Anna Maria Pertl | A | Schwarzenegger* (Aurelia) |
| spouse | Shakespeare | Anne Hathaway | A | - |
| spouse | Mozart | Constanze Weber | C | - |
| birth_state | Stephen King | Maine | M | Elvis* (Mississippi) |
| birth_state | Michael Jackson | Indiana | I | - |
| (cross-relation) ex_wife / spouse | Schwarzenegger | Maria Shriver | M | Shakespeare's and Beethoven's mothers also M (different relation) |

### Sports

| relation | bridge | answer | letter | bridges sharing the letter |
|---|---|---|---|---|
| playing_area | tennis | court | C | golf, basketball |
| playing_area | golf | course | C | tennis, basketball |
| playing_area | basketball | court | C | tennis, golf |
| playing_area | boxing | ring | R | ice hockey |
| playing_area | ice hockey | rink | R | boxing |
| playing_area | baseball / cricket | field, diamond * / pitch, field, oval * | F/D, P/F/O | each other (F) |
| object_struck | tennis | ball | B | golf, cricket, baseball* |
| object_struck | golf | ball | B | tennis, cricket, baseball* |
| object_struck | cricket | ball | B | tennis, golf, baseball* |
| object_struck | ice hockey | puck | P | - |
| hitting_implement | tennis | racket | R | - |
| hitting_implement | golf | club | C | - |
| hitting_implement | cricket | bat | B | baseball* (bat) |
| hitting_implement | ice hockey | stick | S | - |
| rules_official | basketball | referee | R | boxing, ice hockey, golf* |
| rules_official | baseball | umpire | U | cricket, tennis* |
| rules_official | cricket | umpire | U | baseball, tennis* |
| rules_official | boxing | referee | R | basketball, ice hockey, golf* |
| rules_official | ice hockey | referee | R | basketball, boxing, golf* |
| players_per_side | basketball / baseball / cricket / boxing / ice hockey | five / nine / eleven / one / six | F / N / E / O / S | boxing O with tennis* (one) |
| game_segment | golf / basketball / baseball / boxing / ice hockey | hole / quarter / inning / round / period | H / Q / I / R / P | baseball I with cricket* (innings); golf's actual Llama answer "round" = boxing R |
| governing_body | cricket | ICC | I | tennis* (ITF), ice hockey* (IIHF) |
| hand_gear | boxing | gloves | G | cricket*, baseball*, ice hockey*, golf* |
| scoring_officials | boxing | judges | J | - (but template-guessable) |
| zero_score | tennis / cricket | love / duck | L / D | - |
| most_majors_man | tennis / golf | Novak Djokovic / Jack Nicklaus | N / J | - |
| first_major | tennis / golf | Australian Open / the Masters | A / M | - |
| mens_team_competition | tennis / golf | Davis Cup / Ryder Cup | D / R | - |
| most_career_points | basketball / ice hockey | LeBron James / Wayne Gretzky | L / W | - |
| league_trophy | basketball / baseball / ice hockey | Larry O'Brien Trophy / Commissioner's Trophy / Stanley Cup | L / C / S | - |
| championship_series | baseball | World Series | W | - (basketball NBA Finals* N, ice hockey Stanley Cup Final* S) |

## Caveats on this review

- All guessability judgments (priors such as court, ball, Los Angeles, red, Mary/Maria) are my expectations, not measurements. The screen's high composition rates for these hops are consistent with guessing but do not prove it.
- The screen predates the sports entity hops (revision 3) and possibly some celebrity first-hop swaps, so those have no numbers here.
- Egypt longest_river, Schwarzenegger birth_country and Shakespeare death_city are absent from the screen parquet; treat them as unscreened.
- Implied answers (marked *) and all proposed replacement facts are from general knowledge and not web-checked.

## Suggested empirical check (not run)

Measure each second hop's hit rate when the bridge is wrong or missing, and drop hops where it is high:

1. **Wrong-bridge control:** ask the same three-hop question with first hops from the other bridges of the same type (for example "the playing area of the sport that Tiger Woods is famous for", target letter still tennis's C). The fraction answering the target letter estimates how much credit a wrong bridge earns.
2. **No-bridge control:** replace the first hop with a neutral phrase ("a certain sport", "a certain country", "a certain famous person") and record how often the target letter appears.

Both are about 30-50 questions per second hop (about 100 second hops in total, so a few thousand API calls per model), similar in size to the existing knowledge screen.
