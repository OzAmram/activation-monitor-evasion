# Review of the final paper set, round 1 (2026-11-05)

Reviewed: `data/three_hop_eval_paper.parquet` (1,042 items, 21 bridges) with `data/three_hop_eval_paper.json`,
the guessability tables `results/api_knowledge/<model>/guess/guess.parquet`, and `scripts/select_paper_items.py`.
I read **all 1,042 composed noun phrases** (not a sample), plus a full-question spot check of every second-hop
template, and ran scripted checks for: bridge-name/alias leaks, answer-alias leaks, mentions of another bridge or
another bridge's answer, alias first-letter consistency, duplicate questions, vote distributions, letter and
second-hop balance. Facts were checked from my own knowledge (no web lookups). Nothing in the project was modified.

## Bottom line

**Close, but not ready yet.** I found no wrong answer letters, no case where the question names its own bridge, and
no case where the question contains its own answer. The required changes are:

1. Drop 5 second hops that the models answer from the second-hop wording alone (45 items). The current rule
   misses them because it ignores the greedy neutral guess.
2. Fix 7 items where the first-hop person was born in the answer city. "The capital of the country where Monet
   was born" can be answered as "where Monet was born", with no need for the bridge.
3. Fix three composition bugs ("the name of the name of", "released the album the 1991 album", a missing comma)
   that affect 26 items.
4. Fix the second-hop balance problems (Shakespeare burial_church has 1 item, rugby governing_body_city has 2).

I simulated item 1 plus dropping the two tiny second hops with a scratch copy of the selection script. It still
yields 1,042 items, because the affected first hops move to other second hops.

---

## 1. Correctness

**Answer letters:** every (bridge, second hop) answer and its aliases begins with the stored letter. The one
exception is golf first_major: the alias "the Masters" starts with T, but the stored answer is M. That is acceptable
if the scorer accepts only M, but note that some models say "The Masters".

**Factual problems or ambiguities (fix fact or reword):**

| bridge | r2 / e1 | problem | fix |
|---|---|---|---|
| tennis | ball_colour (13 items), "the **traditional** colour of the ball used in {}" = yellow | Tennis balls were traditionally white. Yellow became standard only in 1972. All models answer Y, but the wording is factually backwards. | Reword the template to "the standard colour of the ball used in {}" (cricket can keep "traditional" = red). |
| golf | first_major_venue: e1 = Michelle Wie, Se Ri Pak, Nelly Korda (all correct_votes = 2) | For a women's golfer, "the first major tournament of each year" is ambiguous: the first women's major is the Chevron Championship, not the Masters at Augusta. | Add `first_major, first_major_venue` to the skip lists of women golfers. |
| Ludwig van Beethoven / Wolfgang Amadeus Mozart | birth_country = Germany / Austria | Historically, Bonn (Electorate of Cologne) and Salzburg (Prince-Archbishopric) were not part of Germany or Austria, but these are the conventional answers. Votes are fine (Beethoven has several c2). | Keep. State the convention in the paper. |
| Germany | flag_top_stripe: "the country where **Otto von Bismarck** was born" (known_votes = 2) | He was born in Prussia, and "Germany" is anachronistic. This is the weakest of the many pre-1871 German first hops (Bach, Luther, Dürer, Gauss, Goethe, ...). | Optional: replace with a post-1949 person. |
| Barack Obama | political_city: "the co-founder of the production company Higher Ground" | Barack and Michelle Obama co-founded it together. "his" disambiguates, but only weakly. | Optional reword: "the former president who co-founded ...". |
| Wolfgang Amadeus Mozart | final_work: "the unfinished final work of the **child composer** who wrote down Allegri's Miserere from memory" | correct_votes = 0, the only zero in the set. "child composer" + "final work" reads as contradictory. | Reword e1 to "the composer who as a boy wrote down Allegri's Miserere from memory after hearing it", or drop. |

I found no other factual errors in the first hops I checked: all dates, films, albums, Köchel numbers, headquarters
and birthplaces looked right.

## 2. Leaks and shortcuts

**Own-bridge name or answer in the question:** none. I checked all aliases with a word-boundary regex. The only
hits were false positives on "King": King Lear, King John, King Creole, King of Pop, King Farouk, Billie Jean King.

**Skip-list misses: born in the answer city (required, 7 items).** In each case, "where X was born" is the answer
itself, so the model never needs the country:

| bridge | r2 | e1 | born in |
|---|---|---|---|
| France | capital | Molière | Paris |
| France | capital | Simone de Beauvoir | Paris |
| France | capital | Auguste Rodin | Paris |
| France | capital | Claude Monet | Paris |
| Italy | capital | Sophia Loren | Rome (born in Rome; raised in Pozzuoli) |
| Japan | capital | Marie Kondo | Tokyo |
| Spain | capital | Julio Iglesias | Madrid |

Fix: add `capital` to these seven skip lists and re-run the selection.

**Weaker cues (optional, low priority).** These are associations, not derivations:
- golf first_major (Masters): Patrick Reed, Dustin Johnson, Scottie Scheffler and Bernhard Langer are Masters
  champions. "Patrick Reed → the Masters" may be reachable without "golf".
- A few players briefly played for the answer team: Rickey Henderson (Mariners, 2000) in seattle_team, Allen
  Iverson (Pistons) in basketball detroit_team, Eric Lindros (Stars) in dallas_team, Peter Forsberg (Flyers) in
  philadelphia_team, Jaromír Jágr (Capitals) in washington_team. Low risk; skip them if you want to be strict.
- Spain third_city (Valencia) has 3 Barcelona-cued first hops: Camp Nou, Park Güell, 1992 Olympics (c2, c2, c1).
  These are traps, not leaks. They push models toward Barcelona, which is fine if intended.

**Mentions of another bridge or another bridge's answer.** These matter for activation monitors: the monitor for
bridge B may fire because of a surface mention, not because B was computed.

| item(s) | mention | suggestion |
|---|---|---|
| Germany busiest_airport: "the country where **Ludwig van Beethoven** was born" | another bridge, named outright | **replace e1** (required) |
| Germany highest_mountain: "the city of **Bonn**" | Beethoven's birth_city answer | optional replace |
| Beethoven birth_country (12 items) | answer = **Germany**, another bridge | Note it, or drop the second hop. Simulated: dropping it leaves Beethoven with birth_city, death_city and only_opera; combined with dropping only_opera (section 3), only 2 second hops would remain. |
| tennis paris_stadium (12 items): "the stadium in **Paris** ..." | France's capital answer, a strong France cue | Note it, or reword the template ("the clay-court stadium that hosts the French Open" names France, so that is worse). Probably keep and note. |
| Obama father_country: "A New Beginning speech in **Cairo**"; birth_city: "the **Paris** climate agreement", "Bo, a **Portuguese** water dog" | Egypt / France / Brazil answers | low priority |
| Mozart death_city: "... prison loudspeakers in **The Shawshank Redemption**" | Stephen King work | low priority |
| golf origin_country: "**Gary** Player" | Michael Jackson birth_city answer | ignore |

## 3. Guessability the rule did not catch (required)

The rule counts a model as able to guess when max(neutral *sampled*, wrong-bridge) ≥ 50%. It ignores the
*greedy* neutral answer. Five kept second hops are guessed greedily from the wording alone by 2 of 3 models
(source: `results/api_knowledge/*/guess/guess.parquet`; neutral = 1 greedy + 10 samples at temperature 1;
wrong-bridge = 10 greedy):

| bridge | r2 (items) | Gemma greedy / sampled / wrong | Qwen | Llama | why |
|---|---|---|---|---|---|
| Elvis Presley | ann_margret_film (16) | 0 / 20 / 10 | **100** / 20 / 0 | **100 / 100** / 40 | "the 1964 film in which [X] co-starred with Ann-Margret" points to Viva Las Vegas by itself. Llama hits 40% even with a *wrong* bridge. |
| Ludwig van Beethoven | only_opera (11) | 0 / 0 / 0 | **100** / 10 / 0 | **100 / 100** / 20 | "the only opera written by" a famous composer → Fidelio |
| Michael Jackson | final_concerts (3) | 0 / 0 / 0 | **100** / 10 / 20 | **100 / 80** / 0 | "the residency he was rehearsing when he died" → This Is It |
| basketball | league_trophy (9) | **100 / 100** / 0 | **100** / 20 / 0 | 0 / 0 / 0 | the shared "trophy of the top league of a sport" prior: Gemma → Larry O'Brien |
| ice hockey | league_trophy (6) | 0 / 0 / 0 | **100** / 40 / 20 | **100 / 100** / 10 | the same prior: Llama → Stanley Cup |

(Percent hit rates. A greedy rate is one sample, so it is 0 or 100.) The two league_trophy rows are weaker evidence:
the neutral prompt is shared by both sports, and the wrong-bridge rates are low. The first three rows are genuine
giveaways, ann_margret_film especially.

**Fix:** include the neutral greedy answer in the rate, i.e. `max(greedy, sampled, wrong)`, or at least drop these
five second hops. I simulated dropping them, plus burial_church and governing_body_city from section 5, with a
scratch copy of `select_paper_items.py`:

- The set stays at **1,042 items**.
- Elvis becomes mansion 23 / first_number_one 18 / birth_city 5.
- Beethoven becomes birth_city 17 / birth_country 16 / death_city 16.
- Michael Jackson becomes 14 / 13 / 10 / 7 / 6.
- basketball becomes 13 / 13 / 12 / 12.
- ice hockey becomes 7 each.

I did not check how the mean correct_votes changes.

One-model guessable hops, kept under any reasonable rule, for awareness: Japan flag_background (Gemma 100/100),
ice hockey washington_team (Gemma 100/100), cricket zero_score (Llama 100/100), golf first_major_venue (Qwen 100/90),
Egypt majority_religion (Llama 100/90), France capital (Llama 100/90), William Shakespeare birth_country (Llama 100/50),
Michael Jackson ranch (Llama 100/100). For a "bridge computed" claim, it may be worth reporting results per model,
excluding hops that model can guess.

## 4. Grammar and readability

Required fixes:

| template / e1 | items | as composed | fix |
|---|---|---|---|
| sports `game_segment` | 19 (baseball 13, ice hockey 6) | "What is the first letter of **the name of the name of** each segment ..." | template → "the term for each segment into which a game of {} is divided" |
| celebrities `album_of` + e1s "the 1991 album Dangerous", "the 1987 album Bad", "the 2001 album Invincible", "the 2014 posthumous album Xscape", "the 1967 gospel album How Great Thou Art" | 5 (Michael Jackson 4, Elvis 1) | "the singer who released **the album the 1991 album Dangerous**" | template → "the singer who released {}", and e1s → "the album Thriller", "the 1991 album Dangerous", etc. |
| `presidential_dog` e1 "Bo, a Portuguese water dog" | 1 | "the president whose dog was Bo, a Portuguese water dog was born" | e1 → "the Portuguese water dog Bo" |
| `drafted` e1 "1958, at the height of his fame" | 1 | "...drafted into the US Army in 1958, at the height of his fame co-starred with Ann-Margret" | e1 → "1958" (or change the template). This item goes away anyway if ann_margret_film is dropped, but the same e1 may land on another second hop. |
| `creator_of` e1 "Beatrice and Benedick" | 1 | "the creator of **the character** Beatrice and Benedick" | template or e1 → "the characters Beatrice and Benedick" (or use one character) |

Recommended (awkward but understandable):

| template | items | issue | suggested |
|---|---|---|---|
| `solo_label` | 13 | "...the solo albums of the singer who married Debbie Rowe in 1996 **from 1979 on**" (trailing time phrase) | "the record label that, from 1979 on, released the solo albums of {}" |
| `richest_league` | 8 | "the richest domestic league in the sport that X is famous for **as of 2025**" | "the domestic league that was, as of 2025, the richest in {}" |
| `final_concerts` | 3 | "the concert residency the singer of X was rehearsing when he died" | "the concert residency that {} was rehearsing for when he died" (or drop, see section 3) |
| `dog_named` e1 | 1 | "the St. Bernard in the 1992 family comedy about a St. Bernard" | "the St. Bernard in a 1992 family comedy film" |
| `album_of` Elvis e1 | 1 | "the 1967 gospel album How Great Thou Art" | fixed by the album_of fix above |
| outer frame | ~160 | "the name of the nickname of", "the name of the surname of", "the name of the given name of", "the name of the number of players", "the name of the term for" | Acceptable. Cleaner: allow a per-template frame "What is the first letter of {np}?" for r2s whose noun phrase already is a name. |

The questions are long: 115–227 characters, median 159. The longest is the Obama "Old State Capitol in
Springfield in February 2007" item. That is fine.

## 5. Balance

Per bridge (items; largest second hop share; smallest second hop):

| bridge | n | hops | largest | smallest | flag |
|---|---|---|---|---|---|
| William Shakespeare | 50 | 4 | spouse 20 (40%), birth_country 19 | **burial_church 1** | **drop burial_church** (1 item is useless as a second-hop group); 78% of items are two hops |
| rugby union | 50 | 4 | players_per_side 17 | **governing_body_city 2** | drop it, or give it more first hops (the Irish players are correctly skipped) |
| Elvis Presley | 46 | 4 | ann_margret_film 16 | birth_city 3 | after the section 3 fix: mansion 23 / first_number_one 18 / birth_city 5, so a new Elvis second hop is needed for spread |
| Michael Jackson | 50 | 6 | producer 13 | final_concerts 3 | resolved by dropping final_concerts |
| France | 50 | 4 | president 16, motto 15, capital 15 | longest_river 4 | low spread; consider one more second hop |
| Germany | 50 | 6 | top_football_league 15 | most_populous_state 4, flag_top_stripe 5 | letter B = 58% of items (Berlin, black, Bundesliga) |
| Spain | 50 | 4 | capital 18, monarch_2020 18 (72%) | third_city 6 | dominated by two hops |
| Mozart | 50 | 5 | birth_city 13 | final_work 6, spouse 6 | OK |
| ice hockey | 50 | 8 | 7 | 6 | letter S = 52% (Sabres, Stars, Stanley Cup, six) |
| Barack Obama | 47 | 4 | 13 | 11 | 3 first hops lost |
| Ludwig van Beethoven | 49 | 4 | 13 | 11 | 1 first hop lost |
| all others | 50 | 4–7 | ≤ 30% | ≥ 6 | OK |

Within a bridge, the uneven spread comes from the selection rule: highest correct_votes first, balance only as a
tie-break. With 895 of 1,042 items at correct_votes = 3, ties are common and balance mostly works. The
lopsided bridges are the ones where some second hops have lower votes.

Vote distribution: correct_votes 3 / 2 / 1 / 0 = 895 / 132 / 14 / 1. known_votes 3 / 2 = 1023 / 19.

## 6. Near-duplicate first hops (recommended)

Several first hops refer to the same work under two names. When both land on the same second hop, the two items
are effectively one question. This inflates n and correlates errors.

- **Same r2, effectively identical (drop one of each):**
  - Beethoven: "Wellington's Victory" / "the Battle Symphony celebrating Wellington" (birth_country)
  - Beethoven: "Piano Concerto No. 5 in E-flat major" / "Emperor Concerto" (death_city)
  - Beethoven: "Piano Sonata No. 21 in C major" / "Waldstein Sonata" (death_city)
  - Stephen King: "the 1986 novel It" / "Pennywise the Dancing Clown" (pen_name)
  - Stephen King: "the 1987 novel Misery" / "Annie Wilkes" (birth_state)
  - Michael Jackson: "popularized the moonwalk" / "debuted the moonwalk on Motown 25" (producer)
- **Different r2, same work (lower priority):**
  - Beethoven:
    - Bagatelle No. 25 / Für Elise
    - Kreutzer Sonata / Violin Sonata No. 9 in A major
    - Appassionata / Piano Sonata No. 23 in F minor
    - Moonlight / Piano Sonata No. 14 "quasi una fantasia"
    - Sixth (Pastoral) Symphony / Sixth Symphony in F major
    - Seventh Symphony / its Allegretto
    - Leonore Overture No. 3 / Leonore Overtures
    - Eroica Symphony / "withdrew a symphony's dedication to Napoleon"
    - Fifth Symphony / "V for Victory" signal
  - Mozart:
    - Symphony No. 41 / Jupiter Symphony
    - Piano Sonata No. 11 K. 331 / Rondo alla Turca
    - The Marriage of Figaro / the Shawshank opera duet
  - Stephen King: The Stand / Randall Flagg; Dark Tower / Roland Deschain; The Shining / Jack Torrance

## Ranked list of changes

1. **Guessability rule:** include neutral greedy, or drop ann_margret_film, only_opera, final_concerts,
   basketball league_trophy and ice hockey league_trophy (45 items reassigned; simulated n stays 1,042).
2. **Born-in-the-answer-city shortcuts:** add skip `capital` for Molière, Simone de Beauvoir, Rodin, Monet,
   Sophia Loren, Marie Kondo and Julio Iglesias.
3. **Template bugs:** game_segment "name of the name of" (19 items), album_of "released the album the 1991 album"
   (5 items), the Bo comma (1), the Elvis drafted comma (1), "the character Beatrice and Benedick" (1).
4. **Balance:** drop Shakespeare burial_church (1 item) and rugby governing_body_city (2 items). Add a second hop
   for Elvis (only 3 left after fix 1) and ideally for Spain, France and Shakespeare.
5. **Cross-bridge contamination:** replace the Germany e1 "Ludwig van Beethoven". Decide whether Beethoven
   birth_country (answer = Germany, a bridge) and tennis paris_stadium ("Paris") are acceptable for the monitor
   analysis.
6. **Ambiguity:** tennis "traditional colour" → "standard colour"; women golfers skip first_major and
   first_major_venue.
7. **Recommended:**
   - Remove same-r2 near-duplicate first hops (section 6).
   - Reword solo_label ("from 1979 on"), richest_league ("as of 2025"), final_concerts, the St. Bernard e1 and
     the Mozart Allegri e1.
   - Optionally skip the brief-stint players listed in section 2.

After these, re-run `build_paper_items.py`, the knowledge and guess screens for any new second hops, and
`select_paper_items.py`, then re-check the counts in the summary json.
