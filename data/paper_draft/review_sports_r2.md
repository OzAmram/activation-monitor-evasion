# Review of sports.yaml, round 2 (revision 5)

Date: 2026-11-05. Reviewer: Claude (read-only; no yaml edited).
Reviewed: `data/paper_draft/sports.yaml` working copy (revision 5, 7 bridges).
Evidence: `results/api_knowledge/{google__gemma-4-31b-it, qwen__qwen3.5-27b, meta-llama__llama-3.3-70b-instruct}/paper/checks.parquet`.

**What the evidence covers.** The screen holds only the old generic second hops. Of the current second hops it tests just
love, duck, five, nine, six, quarter, inning and period. All three models know all of them, and full-question accuracy is 0.94-1.00, except cricket duck in Qwen (0.58, 28/48).
All 324 first hops in the screen were known by all three models (hop1_known = 1). Not screened: tennis Safin, Courier, Kvitová, Rosewall, Chang, Dementieva; golf Lowry, Day, Woosnam, Price; basketball Cousy, Moses Malone, Morant, Baylor; baseball Schmidt, Ozzie Smith, Brett; cricket Inzamam, Ashwin, Miandad; ice hockey Clarke, Potvin, Trottier, Dionne; **all 50 American football first hops**.
Everything else below is my judgement from general knowledge, not measurement. No guessability run exists yet (`scripts/api_guessability.py` has no output under `results/api_knowledge/*/guess/`).

## Bottom line: needs changes

Required:
1. **City-team hops whose answer starts with the city's letter: drop Bruins (Boston, B), Penguins (Pittsburgh, P), Seahawks (Seattle, S).** A model that answers with the city prefix ("Boston Celtics", "Pittsburgh Steelers", "Seattle Mariners") hits these targets from any bridge, so the template gives the letter away. The wrong-bridge answers make it worse: Pittsburgh Pirates (P) for baseball, Seattle SuperSonics/"Sonics" (S) for basketball.
2. **Person answers: fix one letter convention and drop the hops that break under it.** Full name and surname give different letters: Novak Djokovic N / Djokovic D, Jack Nicklaus J / Nicklaus N, Wayne Gretzky W / Gretzky G, James Naismith J / Naismith N (also "Dr. Naismith" D), Tom Brady T / Brady B, Walter Camp W / Camp C, LeBron James L / James J. Only Bill Belichick (B/B) is stable. The worst case is **most_majors_man**: golf's surname letter (Nicklaus N) equals tennis's full-name letter (Novak N), so this hop also collides across bridges. Recommendation: drop most_majors_man for both tennis and golf. For the others, either measure which form each model uses or accept some false negatives, and state the convention in the paper.
3. **Golf drops to 3 or 4 good hops.** It loses most_majors_man (item 2), and three of its five hops are "major"-based templates that narrow the sport to tennis or golf. "the Masters" also reads as "The Masters" (T). It needs at least one new hop. Suggested: "the country where {} originated" → golf Scotland (S). Golf is the only listed bridge to use it, and it stays distinct for others: ice hockey Canada (C), cricket England (E), the US sports United States (U).
4. **"the" answers:** "the Masters" and "the Ashes" are often written "The ...", which gives T. `scripts/report/second_hop_collisions.py` strips the article, but a model answering a single letter may not. Test them, or swap the cricket hop if the screen shows T answers.
5. **Missing skips** (the first hop reaches the answer directly): Tiger Woods → most_majors_man (the Nicklaus record chase; moot if the hop is dropped); Alexander Ovechkin → most_career_points (he broke Gretzky's goal record in April 2025); Randy Moss → most_championships_player and most_championships_coach (2007 Patriots with Brady and Belichick).
6. **Duplicate first hop:** "Vince Lombardi" and "the Vince Lombardi Trophy" are both in American football. Replace one, preferably the trophy.

Recommended, not strictly required:
- Baseball league_trophy Commissioner's Trophy: models often say "World Series trophy" (W). I expect this to fail often; drop it if the screen confirms (baseball keeps 7).
- Multi-sport first hops, the same category as the excluded Ashleigh Barty: Althea Gibson (also played on the LPGA golf tour), Fred Perry (1929 world table tennis champion; also a clothing brand), Ian Botham (professional football for Scunthorpe United), Michael Jordan (minor-league baseball, 1994). Milder cases: Andrew Flintoff (one professional boxing fight), Dennis Rodman (pro wrestling), Viv Richards (football for Antigua), Bob Gibson (Harlem Globetrotters). Replace at least Gibson, Perry and Botham. Jordan can stay with a note, like Elway.
- Template-prior risk, to measure with the guessability script before trusting the results: "the term for a score of zero" → love is the stock trivia answer; "Hall of Fame town" → Cooperstown/Canton (C) is the default guess, which also covers 2 of the 5 listed bridges; "oldest tournament" → Wimbledon; "inventor of" → Naismith.

After required fixes 1-3 the counts are: tennis 5, golf 4 (with Scotland), basketball 10, baseball 8 (7 without Commissioner's), cricket 5, ice hockey 7, American football 7. Every bridge has at least 4.

---

## Per-bridge verdicts

Letters are of the canonical answer. "Implied" means the answer for a bridge where the hop is not listed. Those matter because a model that resolves the wrong bridge produces them.

### Tennis (T)
| hop | answer | verdict |
|---|---|---|
| zero_score | love (L) | ok (screened: comp 1.00/1.00/1.00). Template-prior risk: "love" is the stock answer to "zero score" even without the sport. Run the guessability control. |
| most_majors_man | Novak Djokovic (N) | **problem**: surname Djokovic gives D; golf's surname Nicklaus gives N, a cross-bridge collision; the template narrows to tennis or golf. **Drop.** |
| oldest_tournament | Wimbledon (W) | ok. Implied golf: The Open (O/T). Optional skip: Federer (8 Wimbledon titles, strong association). |
| first_major | Australian Open (A) | ok on letter. The template narrows to tennis or golf (two bridges, at the limit of the rule). |
| mens_team_competition | Davis Cup (D) | ok. The Fed Cup skip is right. |
| hall_of_fame_town | Newport (N) | ok, untested; knowledge is moderately likely. With most_majors dropped, N is no longer shared within tennis. |

First hops: Althea Gibson (LPGA golf) and Fred Perry (table tennis champion, clothing brand) are multi-sport; replace them. Unscreened and less famous: Elena Dementieva, Ken Rosewall, Marat Safin. "the Fed Cup" is renamed (noted) and fine. "Roland Garros" and "the ATP Finals" are fine.

### Golf (G)
| hop | answer | verdict |
|---|---|---|
| most_majors_man | Jack Nicklaus (J) | **problem**: surname N collides with tennis's N; the template narrows to tennis or golf; Tiger Woods is a direct shortcut. **Drop.** |
| first_major | the Masters (M) | **problem (weak)**: "The Masters" → T; the template narrows to tennis or golf. Keep only if the screen shows M answers. |
| mens_team_competition | Ryder Cup (R) | ok (possible wrong answer: Presidents Cup, P). The Solheim Cup skip is right. Optional skip: Colin Montgomerie (famous mainly for the Ryder Cup). |
| venue_home | St Andrews (S) | ok ("the Old Course", O, is a minor risk). |
| oldest_major_trophy | Claret Jug (C) | ok. The template narrows to golf or tennis, but implied tennis (the Wimbledon trophy, no common name) does not give C. |
| **add** origin_country | Scotland (S) | suggested replacement; see bottom line, item 3. |

Fact note: the World Golf Hall of Fame moved from St. Augustine to Pinehurst in 2024, so do not add golf to hall_of_fame_town.
First hops: Augusta National and the Solheim Cup skips are right. Shane Lowry, Jason Day, Ian Woosnam and Nick Price are unscreened and should be fine.

### Basketball (B)
| hop | answer | verdict |
|---|---|---|
| players_per_side | five (F) | ok (screened 0.98-1.00) |
| game_segment | quarter (Q) | ok (screened). Implied American football is also quarter: Q is shared by 2 bridges, which is acceptable. |
| most_career_points | LeBron James (L) | ok. Rare surname-only "James" gives J. Kareem skip is present. |
| league_trophy | Larry O'Brien Trophy (L) | ok. Implied American football Lombardi Trophy (L): 2 bridges, acceptable. The NBA skip is right. |
| hall_of_fame_town | Springfield (S) | ok |
| inventor | James Naismith (J) | ok on facts; **letter instability**: Naismith N, "Dr. Naismith" D. Implied tennis is Walter Wingfield (W), not J. |
| boston_team | Celtics (C) | ok ("Boston Celtics" B is a false negative only) |
| detroit_team | Pistons (P) | ok |
| toronto_team | Raptors (R) | ok |
| miami_team | Heat (H) | ok |

First hops: skips look complete. Michael Jordan played minor-league baseball; keep him with a note. Dennis Rodman did pro wrestling (mild). Bob Cousy, Moses Malone, Ja Morant and Elgin Baylor are unscreened.

### Baseball (B)
| hop | answer | verdict |
|---|---|---|
| players_per_side | nine (N) | ok (screened 0.94-1.00) |
| game_segment | inning (I) | ok (screened). Implied cricket innings (I): 2 bridges, acceptable. |
| league_trophy | Commissioner's Trophy (C) | **weak**: "World Series trophy" (W) is the common answer, so expect a low pass rate. Drop if the screen confirms. |
| hall_of_fame_town | Cooperstown (C) | ok. Canton (C) for American football is a 2-bridge collision (acceptable), but C is also the template-alone guess; measure it. |
| boston_team | Red Sox (R) | ok but unstable ("Sox" S, "Boston Red Sox" B); false negatives only. |
| detroit_team | Tigers (T) | ok |
| seattle_team | Mariners (M) | ok |
| houston_team | Astros (A) | ok |

First hops: skips are fine. Optional: Cy Young (Boston Americans 1901-08) skip boston_team; Rickey Henderson (Mariners, Red Sox briefly) is mild. Mike Schmidt, Ozzie Smith and George Brett are unscreened but famous.

### Cricket (C)
| hop | answer | verdict |
|---|---|---|
| zero_score | duck (D) | ok (screened: comp 1.00 Gemma, 1.00 Llama, 0.58 Qwen) |
| venue_home | Lord's (L) | ok |
| most_world_cups | Australia (A) | ok (6 ODI titles; still Australia if T20 titles are counted). Implied answers for other sports are mostly U (USA), Canada C, Japan J; none is A. |
| oldest_international_series | the Ashes (A) | ok on facts; **"The Ashes" → T risk** (see bottom line, item 4). The word "series" leans toward cricket. |
| richest_league | Indian Premier League (I) | ok. Optional: Pat Cummins also skip richest_league (Sunrisers Hyderabad captain). |

First hops: multi-sport Ian Botham (professional footballer), replace; Andrew Flintoff (one professional boxing fight), mild; Viv Richards (football for Antigua), mild. Skip lists for Australians, English players and Indians are complete. Inzamam, Ashwin and Miandad are unscreened.

### Ice hockey (I / H)
| hop | answer | verdict |
|---|---|---|
| players_per_side | six (S) | ok (screened 0.98-1.00) |
| game_segment | period (P) | ok (screened 1.00) |
| most_career_points | Wayne Gretzky (W) | ok on facts; **letter instability** (Gretzky G). **Add skip: Ovechkin.** |
| league_trophy | Stanley Cup (S) | ok; skips (NHL, Canadiens, Conn Smythe) are right. |
| hall_of_fame_town | Toronto (T) | ok; the Sundin and Matthews skips are right. |
| boston_team | Bruins (B) | **problem: drop.** "Boston ..." gives B for any bridge. |
| detroit_team | Red Wings (R) | ok ("Wings" W is a false negative only). Optional: Brett Hull skip (Red Wings, 2002 Cup). |
| pittsburgh_team | Penguins (P) | **problem: drop.** "Pittsburgh ..." gives P for any bridge, and implied baseball Pirates is also P. |
| seattle_team | Kraken (K) | ok |

First hops: Bobby Clarke, Denis Potvin, Bryan Trottier and Marcel Dionne are unscreened and less famous than the rest; they are probably fine. Llama answered "Hockey" for every hockey first hop; the alias covers it.

### American football (A / F)
| hop | answer | verdict |
|---|---|---|
| most_championships_player | Tom Brady (T) | ok on facts (7). Letter instability: Brady B. **Add skip: Randy Moss.** |
| most_championships_coach | Bill Belichick (B) | ok (6 as head coach; stable letter). **Add skip: Randy Moss.** |
| hall_of_fame_town | Canton (C) | ok (2-bridge C with Cooperstown, acceptable; same template-prior caveat). |
| inventor | Walter Camp (W) | **weak; expect failures.** "Inventor" is a loose fit and models may say nobody invented it or name rugby. Surname Camp gives C. Implied tennis Walter Wingfield (W): 2 bridges, acceptable. Keep only if the screen passes it. |
| detroit_team | Lions (L) | ok |
| seattle_team | Seahawks (S) | **problem: drop.** "Seattle ..." gives S for any bridge, and implied basketball SuperSonics is also S. |
| pittsburgh_team | Steelers (S) | ok once Penguins is dropped |
| dallas_team | Cowboys (C) | ok |

First hops: Vince Lombardi and the Vince Lombardi Trophy are a duplicate; replace the trophy. Jim Kelly shares his name with a martial-arts actor (mild). Elway and Mahomes are handled in the notes. The whole bridge is unscreened, so run the knowledge screen before use. I expect the first hops to pass. The second hops I expect to be weak are Walter Camp and, to a lesser degree, the city teams answered with a city prefix.

## Facts checked (from general knowledge, not web-verified)
All listed answers are correct as of 2025 to my knowledge: Djokovic 24, Nicklaus 18, LeBron (passed Kareem in 2023), Gretzky, Brady 7, Belichick 6, Australia 6 ODI titles, Wimbledon 1877, the Ashes 1882, Newport, Springfield, Cooperstown, Toronto, Canton, and the team nicknames. "Toronto" is a city, not a town (noted in the yaml; harmless).
