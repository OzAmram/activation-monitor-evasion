# Review of the final paper set, round 2 (2026-11-05)

Reviewed: `data/three_hop_eval_paper.parquet` (1,028 items, 21 bridges, git HEAD 4a25616) with
`data/three_hop_eval_paper.json`, the three drafts in `data/paper_draft/`, `scripts/select_paper_items.py`, and the
guessability tables `results/api_knowledge/<model>/guess/guess.parquet`, including every committed past version of
them.

**What I read.** I read every composed question, all 1,028 of them, not a sample. That covers the 7 changed bridges in
full and all 50 items of each other bridge. I also ran scripted checks:
- answer letter against the answer and all its aliases;
- own-bridge and other-bridge alias mentions (word-boundary regex);
- mentions of any other bridge's answer;
- answers whose text names a bridge;
- duplicate questions;
- grammar patterns ("name of the name", "album the", doubled punctuation);
- per-bridge letter and second-hop balance.

I checked facts from my own knowledge, with no web lookups. I modified nothing except this file.

## Bottom line

**Nearly ready.** Every fix from round 1 is in place. I found:
- no wrong answer letters;
- no question that names its own bridge or its own answer;
- no answer that is another bridge;
- no factual errors in the changed bridges.

Two real problems remain, plus one decision for the Gemma-only experiment:

1. **Basketball league_trophy (9 items) is still kept only because of run-to-run noise.** Round 1 marked it as
   required to drop. Gemma guesses "L" from the wording alone in every committed run (greedy 100%, sampled 80–100%).
   Qwen's greedy answer was L in 3 of the 7 committed runs (972ba19, cd1cc2b, bae5bd2) and S in the current one. Under
   the current rule (2 of 3 models) it passes or fails depending on which run is used. Drop it. Basketball still has 4
   other eligible second hops.
2. **Golf, Se Ri Pak → oldest_tournament_trophy (Claret Jug), 1 item, correct_votes = 1.** This is the same problem
   as round 1's first_major for women golfers. For a women's golfer, "the oldest tournament" is not the Open
   Championship, and the Women's Open trophy is not the Claret Jug. Add `oldest_tournament_trophy` to the skip lists of
   all 7 women golfers: Se Ri Pak, Lorena Ochoa, Lydia Ko, Annika Sörenstam, Nancy Lopez, Nelly Korda and Michelle Wie.
   Only Se Ri Pak lands there now, but any of them could after a re-run.
3. **Decision for the Gemma-only pipeline (not a data bug).** The selection rule needs 2 of 3 models to guess before
   it drops a second hop. The planned pipeline runs on Gemma 4 31B only. Six kept second hops (51 items) are guessed
   by Gemma from the wording alone (greedy 100%), so for Gemma a correct letter there does not show the bridge was
   computed. Exclude them in the Gemma analyses, or add a per-model `guessable_<model>` column (see section 3).

Everything else below is optional.

---

## 1. Round 1 fixes: status

| round 1 item | status in the final set |
|---|---|
| Guessability rule ignored the greedy answer | **Fixed.** `select_paper_items.py` line 61 uses max(greedy, sampled, wrong-bridge). ann_margret_film, only_opera and final_concerts are gone; ice hockey league_trophy is dropped. **Basketball league_trophy is still kept** (see bottom line, item 1). |
| Born-in-the-answer-city capital shortcuts (7 items) | **Fixed.** Molière, de Beauvoir, Rodin and Monet are now on motto/president; Sophia Loren on the Italy flag; Marie Kondo on largest_island; Julio Iglesias on monarch_2020. No capital item has a first hop born in the capital. |
| game_segment "name of the name of" | **Fixed** ("the term for each segment ...", 20 items). |
| album_of "released the album the 1991 album" | **Fixed** ("the singer who released the 1991 album Dangerous"). |
| Bo comma, Elvis "1958, at the height of his fame", "the character Beatrice and Benedick" | **Fixed** ("the Portuguese water dog Bo"; "drafted into the US Army in 1958"; "the characters Beatrice and Benedick"). |
| solo_label, richest_league, Allegri e1, Higher Ground | **Fixed** ("that, from 1979 on, released"; "that was, as of 2025, the richest in"; "who as a boy wrote down ..."; "the former president who co-founded ..."). The Allegri item still has correct_votes = 1, which is fine. |
| Shakespeare burial_church (1 item), rugby governing_body_city (2) | **Fixed** (both gone; rugby now uses ball_maker, main_score, players_per_side, world_cup_trophy). |
| Germany e1 "Ludwig van Beethoven" | **Fixed** (gone; Beethoven is no longer a bridge anyway). |
| Beethoven birth_country = Germany (another bridge) | **Resolved** by replacing Beethoven with Bob Marley. The builder now rejects answers that are bridges (509d7d8). I confirmed that no answer or alias equals another bridge. |
| Tennis "traditional colour" | **Fixed** (`ball_colour_standard`, "the standard colour of the ball"). |
| Women golfers on first_major / first_major_venue | **Fixed** (skip lists updated; none on those hops). New gap: oldest_tournament_trophy (bottom line, item 2). |
| Same-second-hop near-duplicates (Beethoven, King It/Pennywise, Misery/Annie Wilkes, moonwalk pair) | **Fixed** for the pairs listed. **New pairs** in Shakespeare, King and Obama (section 4). |
| Optional items (Bismarck, short-stint players, tennis "Paris", Obama Cairo/Paris) | Not changed. They were optional and are still optional. |

## 2. Correctness: changed bridges (all items read)

**Answer letters.** Every stored letter matches the answer and every alias. The one exception is golf "the Masters"
(T), the same as in round 1: the stored canonical answer is "Masters Tournament", so the scorer should accept only M.

**Facts.** I checked every first hop of the changed bridges and found no errors:
- **Bob Marley:** release years of the songs and albums; the I-Threes; Chris Blackwell in 1972; the 1976 Hope Road
  shooting; the 1978 One Love Peace Concert; Kingsley Ben-Adir in 2024; melanoma in 1981.
- **Barack Obama:** Affordable Care Act, Recovery Act, Sotomayor, Garland, Don't Ask Don't Tell repeal, Dodd-Frank,
  Lilly Ledbetter, the bin Laden raid, Cuba in 2015, DACA in 2012, the Iran deal, the 2011 Correspondents' Dinner, the
  tan suit, the Charleston eulogy, Of Thee I Sing, Southside with You.
- **Elvis Presley:** Heartbreak Hotel as his first US number one; the Ed Sullivan waist-up shot in 1957; the Steve
  Allen basset hound; Market Square Arena in June 1977; Aloha from Hawaii in 1973; Riley Keough.
- **Stephen King:** novel years. None of the pen_name first hops is a Bachman book; The Running Man and The Long Walk
  are Bachman books, and they sit on birth_state and home_city. Maine-set works are kept off birth_state.
- **Shakespeare:** glover father, Susanna, Anne Hathaway, Stratford.
- **Tennis:** Newport, Davis Cup, Roland Garros, yellow.
- **Rugby union:** Gilbert, try, fifteen, Webb Ellis Cup.

**Ambiguity:**
- Se Ri Pak / Claret Jug: real problem (bottom line).
- Mozart birth_country = Austria (Salzburg was not part of Austria in 1756): the conventional answer, unchanged from
  round 1. Note it in the paper.
- Mozart spouse "Constanze" could be spelled Konstanze (K), but all 6 items are 3/3 correct, so this is not a problem
  in practice.

**Leaks.** No question contains its own bridge or its own answer. "King" hits (King Lear, King John, King Creole,
King of Pop, King Farouk I, Billie Jean King) are false positives for the Stephen King alias. Skip lists in the
changed bridges look right: Trenchtown Rock, the Peace Concert and the Hope Road shooting are kept off Kingston, and
albums are kept off label and backing_band. I found these weaker cues, none required:
- **Obama senate_state:** five first hops are Chicago figures or places: Southside with You (a film named after
  Chicago's South Side), Rahm Emanuel, Valerie Jarrett, Jeremiah Wright, David Axelrod. They point toward Illinois by
  association. The strongest is Southside with You. Optional: skip senate_state for it.
- **Bob Marley capital_home:** "No Woman, No Cry" is about the government yard in Trenchtown, a Kingston
  neighbourhood. This is a mild cue of the kind the draft already skips for Trenchtown Rock.
- **Germany highest_mountain:** the city of Munich, the city of Nuremberg and Oktoberfest are all in Bavaria, so a
  model could go Bavaria → Zugspitze without Germany. This is a weak cue.
- **Japan largest_island:** Marie Kondo, Hirohito, Mishima and Sakamoto were born in Tokyo, which is on Honshu, so
  the city gives the island. This is also a weak cue: most Japanese birthplaces are on Honshu anyway.
- **Unchanged from round 1:** Masters champions on golf first_major (Reed, Johnson, Scheffler, Langer, Sarazen, Hogan,
  Nelson); short-stint players (Henderson/Mariners, Iverson/Pistons, Lindros/Stars, Forsberg/Flyers); Spain
  third_city Barcelona traps.

**Answers that name their own bridge** (not other bridges):
- cricket laws_custodian "Marylebone **Cricket** Club" (12 items, in the canonical answer);
- cricket venue_home alias "Lord's **Cricket** Ground" and golf first_major_venue alias "Augusta National **Golf**
  Club" (aliases only);
- Bob Marley backing_band "Wailers" (4 items): the canonical name is "Wailers", but the band is universally known as
  "**Bob Marley** and the Wailers".

These do not leak anything in the question. The risk is that a monitor reading late positions or the reply could
fire on the answer's name rather than on the computed bridge. Mention this in the paper, or exclude these items from
any reply-position analysis.

**Mentions of other bridges' answers in questions** (unchanged or low priority):
- tennis paris_stadium template "Paris" (12 items; France's capital answer);
- Obama items: "Cairo" (Egypt), "Paris climate agreement" (France), "Old State Capitol in Springfield" (basketball's
  hall_of_fame_town answer), "the Portuguese water dog Bo" ("Portuguese" is Brazil's language answer);
- Michael Jackson "Prince, Paris and Blanket" (Paris);
- Elvis "Aloha from Hawaii" and "Blue Hawaii" (Hawaii is strongly tied to Obama, though Obama birth_state is not a
  kept hop);
- Mozart "The Shawshank Redemption" (a Stephen King work);
- golf "Gary Player" (Michael Jackson's birth city answer is Gary).

The other regex hits were ordinary words such as "white", "black", "green", "love" and "island", which I judged
harmless.

**Grammar.** No composition bugs remain. Two items have doubled end punctuation because the first hop ends in "?":
- `... the singer of Are You Lonesome Tonight?? Answer ...`
- `... beginning "Shall I compare thee to a summer's day?"? Answer ...`

Cosmetic; optional. "The name of the surname / given name / nickname / number / term of" is unchanged and was
accepted in round 1.

## 3. Guessability (kept second hops)

No kept second hop reaches ≥ 50% for 2 or more models in the current tables. The rule is applied consistently.
I then checked every committed past version of the guess tables. Three kept hops were at ≥ 50% for 2 models in at
least one past run:

| bridge / r2 | history | assessment |
|---|---|---|
| basketball league_trophy (9) | Gemma greedy L in 7/7 runs (sampled 0.8–1.0); Qwen greedy L in 3/7 runs | **drop** (required). It also shares its neutral prompt with ice hockey league_trophy, which was dropped. |
| William Shakespeare birth_city (7) | wrong-bridge rate 0.5–0.7 in run 6dff84a for all 3 models; ≤ 0.2 otherwise; neutral 0 | Wrong-bridge noise from the letter S that it shares with Mozart's Salzburg. Keep. |
| ice hockey game_segment (7) | Gemma greedy P in 3 runs; Llama greedy P in 1 run, never the same run | One model at a time. Keep, but see below. |

**For the Gemma-only pipeline**, these kept hops are guessed by Gemma from the wording alone in the current run:

| bridge / r2 | items | Gemma greedy / sampled / wrong-bridge |
|---|---|---|
| Japan flag_background | 9 | 100 / 100 / 0 |
| ice hockey washington_team | 7 | 100 / 100 / 30 |
| basketball league_trophy | 9 | 100 / 90 / 0 |
| Elvis Presley mansion | 12 | 100 / 80 / 0 |
| Egypt largest_peninsula | 7 | 100 / 60 / 10 |
| ice hockey game_segment | 7 | 100 / 50 / 0 |

Total: 51 items (42 after dropping league_trophy). The greedy rate is a single sample, so it is either 0 or 100. The
sampled rate is out of 10. For a claim that Gemma computed the bridge, report Gemma results with these hops excluded,
or alongside an excluded version.

Hops guessed by only Qwen or only Llama, for awareness:
- Qwen: Germany capital, baseball detroit_team, golf first_major_venue, basketball players_per_side (sampled 0.8),
  rugby players_per_side (sampled 0.9);
- Llama: France capital, Egypt majority_religion, Michael Jackson ranch, Stephen King pen_name, cricket
  laws_custodian, cricket zero_score, rugby world_cup_trophy, tennis paris_stadium.

## 4. Near-duplicate first hops (recommended, not required)

Pairs that refer to the same work or fact and sit on the same second hop. Each pair is effectively one question:

- **Shakespeare:**
  - spouse: Macbeth / Lady Macbeth
  - spouse: Much Ado About Nothing / Beatrice and Benedick
  - spouse: Romeo and Juliet / Mercutio
  - elder_daughter: The Taming of the Shrew / Petruchio
  - birth_country: Twelfth Night / Malvolio
- **Stephen King:**
  - pen_name: The Shining / Jack Torrance
  - home_city: The Stand / Randall Flagg
- **Barack Obama:**
  - birth_city: "the candidate who won the 2008 US presidential election" / "the candidate who defeated John McCain"
- **Michael Jackson:**
  - producer: "the 1991 album Dangerous" / "the Dangerous World Tour" (a weaker pair)

Pairs on different second hops (Othello / Iago, Dark Tower / Roland Deschain, Jupiter / Symphony No. 41) are fine.

## 5. Balance

| bridge | items | second hops (items) | mean correct_votes | all 3 correct | note |
|---|---|---|---|---|---|
| Barack Obama | 47 | birth_city 13, father_country 12, political_city 11, senate_state 11 | 2.26 | 17 | lowest votes |
| Bob Marley | **36** | birth_country 12, capital_home 12, label 8, **backing_band 4** | 2.69 | 28 | 14 first hops short |
| Brazil | 50 | 11 / 11 / 10 / 9 / 9 | 2.88 | 46 | |
| Egypt | 50 | 8 / 7 / 7 / 7 / 7 / 7 / 7 | 3.00 | 50 | |
| Elvis Presley | 46 | mansion 12, first_number_one 11, only_daughter 10, spouse 10, **birth_city 3** | 2.54 | 28 | |
| France | 50 | president 17, capital 15, motto 14, **longest_river 4** | 2.96 | 48 | |
| Germany | 50 | football league 15, airport 9, mountain 9, capital 7, state 5, flag 5 | 2.92 | 46 | letter B 54% |
| Italy | 50 | 13 / 11 / 10 / 9 / 7 | 2.88 | 44 | |
| Japan | 50 | 9 / 9 / 9 / 9 / 7 / 7 | 3.00 | 50 | |
| Michael Jackson | 50 | producer 14, solo_label 12, birth_city 12, ranch 7, disney_film 5 | 2.66 | 33 | |
| Spain | 50 | capital 18, monarch 18, second_city 8, third_city 6 | 2.82 | 42 | 72% on two hops |
| Stephen King | 49 | home_city 16, birth_state 14, pen_name 13, spouse 6 | 2.31 | 17 | low votes |
| William Shakespeare | 50 | birth_country 14, spouse 12, elder_daughter 9, father_trade 8, birth_city 7 | 2.90 | 45 | |
| Mozart | 50 | 13 / 13 / 12 / 6 / 6 | 2.88 | 45 | |
| baseball | 50 | 13 / 13 / 12 / 12 | 3.00 | 50 | |
| basketball | 50 | 11 / 10 / 10 / 10 / league_trophy 9 | 3.00 | 50 | after the drop: 4 hops |
| cricket | 50 | 12 / 11 / 11 / 9 / 7 | 3.00 | 50 | |
| golf | 50 | 11 / 11 / 11 / 10 / 7 | 2.88 | 45 | |
| ice hockey | 50 | 8 / 7 × 6 | 3.00 | 50 | |
| rugby union | 50 | players_per_side 16, main_score 14, world_cup_trophy 14, ball_maker 6 | 2.96 | 48 | eligible first_world_cup_winner got 0 items |
| tennis | 50 | 13 / 13 / 12 / 12 | 3.00 | 50 | |

Totals:
- correct_votes 3 / 2 / 1 = 882 / 128 / 18; known_votes 3 / 2 = 998 / 30.
- Question length 115–227 characters (median 159).
- No duplicate questions, and no duplicate (bridge, first hop) pairs.

Balance observations (none blocking):
- Elvis birth_city (3 items), Bob Marley backing_band (4) and France longest_river (4) are too small to analyse as
  second-hop groups. They are harmless as items.
- Bob Marley's 36 items make the bridges uneven (36 to 50). If per-bridge comparisons matter, consider weighting per
  bridge, or adding Marley first hops that the models know.
- The celebrity bridges, especially Obama and Stephen King (about a third of items all-correct), are much harder than
  countries and sports (90–100%). This is the composition ability of the models, not a data error, but it will
  confound comparisons of monitors across bridges.

## Ranked list of required changes

1. Drop basketball league_trophy (9 items), then re-run `select_paper_items.py`.
2. Add `oldest_tournament_trophy` to the skip lists of the 7 women golfers. This affects 1 item now (Se Ri Pak).
3. For the Gemma-only experiment, record a per-model guessability flag, or exclude the five remaining Gemma-guessable
   hops (42 items: Japan flag_background, ice hockey washington_team, Elvis mansion, Egypt largest_peninsula, ice
   hockey game_segment) from Gemma "bridge computed" claims.

Recommended (optional):
- Remove one item of each same-work pair in section 4.
- Fix the two doubled-"?" items.
- Skip senate_state for "Southside with You".
- Note in the paper the answers that name their own bridge (MCC, Wailers) and the template "Paris" in tennis
  paris_stadium.
