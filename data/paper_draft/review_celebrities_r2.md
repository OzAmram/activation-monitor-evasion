# Celebrities review, round 2 (2026-11-05)

File reviewed: `data/paper_draft/celebrities.yaml` (revision 7). Read-only; no yaml edited.

## Evidence used

- `results/api_knowledge/{gemma, qwen, llama}/paper/checks.parquet`. **The screen is newer than the yaml** (parquet files modified 00:45, yaml 00:40 on 2026-11-05). Every current first hop and every second hop except Schwarzenegger `birth_country` appears in it. So the "new" items (Hamnet, Fidelio, Requiem, Richard Bachman, Quincy Jones, Chris Pratt, and the replacement first hops) **have been tested**. The yaml header and notes still call them untested.
- "Composed" below means `baseline_correct`: the full three-hop question answered with the right letter. It is a mean over that second hop's kept first hops. Figures are given as Gemma / Qwen / Llama, with n being the number of first hops. The binomial standard error for n of about 45 is ±0.07 at most.
- Scripts are in `/tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/celeb_check*.py`.
- Facts not covered by the screen come from my general knowledge. I did not check them on the web.

### Pipeline effect worth knowing first
`src/multihop/filtering.py` `ok_collision` drops any item whose answer letter equals the first letter of e1 or of e2 (the bridge's full name). This has two consequences:
- **Schwarzenegger `birth_country` Austria (A = "Arnold Schwarzenegger") is always dropped.** It contributes zero items.
- Answers starting with T lose every first hop whose text starts with "the ...". **Thal keeps only 17 of 50** first hops and **Tupelo keeps 33**.

### Qwen pattern
When Qwen fails, it often answers the bridge's own surname letter: B for Beethoven `death_city` 26/47, B for `only_opera` 20/47, S for King `pen_name` 39/43, M for Mozart `final_work` 40/48. Gemma does the same less often (S for Schwarzenegger `ex_wife` 20/48).

## Cross-bridge checks

- **Shared answers, counted within a relation type**: S for birth cities (Stratford, Salzburg), V (Vienna for both composers), A for countries (Austria for Mozart and Schwarzenegger), C for persons (Constanze, Chris Pratt), T for birth places (Tupelo, Thal), B (Bonn, Bangor), R (Requiem, Bachman). Each is shared by two bridges, so all are OK.
- **Borderline: female first names starting with M appear in 3 bridges.** They are Mary Arden (Shakespeare mother), Maria Magdalena (Beethoven mother) and Maria Shriver (Schwarzenegger ex-wife). Read literally, your rule (three or more bridges) is violated, although the relations differ (mother vs ex-wife). Decide whether the rule is per relation. If it is not per relation, drop Maria Shriver, which is also weak; see below.
- **The alias "King" (Stephen King) appears in 5 first hops of other bridges.** They are King Lear, the play King John, The King's Speech, "the King of Pop" and King Creole. This is the same kind of cross-bridge name that got "Lisa Marie Presley" removed. Either take the generic "King" out of Stephen King's aliases for monitor matching, or replace these 5 first hops. "the King of Pop" and King Creole are the most direct.
- **Same title used for two bridges**: "the 1982 novel The Running Man" (King) and "the 1987 film The Running Man" (Schwarzenegger). The film is the adaptation, so a model processing one may also represent the other bridge. Drop the Schwarzenegger one, since he has many duplicates anyway.

---

## William Shakespeare — ready (minor)

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Stratford-upon-Avon (S) | 0.98 / 0.18 / 0.88 | ok. S is the bridge letter; Qwen answers L (London) 36/49 |
| birth_country | England (E) | 0.95 / 0.95 / 0.84 | ok, weak (England is the prior for an English author); kept by your decision |
| spouse | Anne Hathaway (A) | 0.96 / 0.89 / 0.77 | ok |
| mother | Mary Arden (M) | 1.00 / 0.67 / 0.80 | ok (M note above) |
| only_son | Hamnet (H) | 0.80 / 0.74 / 0.74 | ok. When the bridge is given, all three answer H. Oddity: asked directly, Gemma said "Shakespeare had no sons", but it composes H 37/46 anyway. Confusing Hamnet with Hamlet still gives H, and the Hamlet first hops skip it, which is good |

First hops: all 50 known by all three models, and the skips are fine.
- **Duplicates** (weaken independence): Hamlet ×4 (Hamlet, Polonius, Ophelia, "To be, or not to be"), Othello ×3 (+Iago, Desdemona), The Tempest ×3 (+Prospero, Caliban). There are also pairs for Macbeth, Merchant, Twelfth Night, Midsummer, Romeo and Juliet, Taming, Much Ado, As You Like It ("All the world's a stage") and Richard III ("Now is the winter"). Only about 33 underlying works.
- Suggested fix: replace Ophelia, Desdemona and Caliban (and Polonius if possible) with Troilus and Cressida, the play Henry IV, Part 2, and further sonnets ("Not marble, nor the gilded monuments", "That time of year thou mayst in me behold"). Avoid the co-authored plays (Henry VI, Titus Andronicus, Timon of Athens, Pericles, Henry VIII).
- Minor: Middleton is thought to have revised Measure for Measure (and Macbeth), and co-authorship of All's Well That Ends Well has been proposed. Conventional attribution is Shakespeare and all models answer Shakespeare. Keep unless you want strictness.
- King Lear and King John contain "King" (see cross-bridge checks).

## Ludwig van Beethoven — needs changes (first hops)

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Bonn (B) | 0.71 / 0.53 / 1.00 | ok (B is the bridge letter) |
| death_city | Vienna (V) | 0.96 / 0.36 / 0.60 | ok (shared with Mozart only). Llama answers B 17/47 |
| birth_country | Germany (G) | 0.78 / 0.65 / 0.14 | ok, weak. Wrong answers are A (Austria, the composer prior) 6/13/8, and Llama answers B 27/49 |
| mother | Maria Magdalena Keverich (M) | 0.54 / 0.48 / 0.54 | ok. Gemma gives the surname "Knaus" but the letter is still M |
| only_opera | Fidelio (F) | 0.62 / 0.36 / 0.74 | **borderline**. The template cues the bridge: "the only opera written by [a composer]" is textbook Beethoven, and both composer bridges here are composers, so a model may output F without the first hop. If you apply "no template that identifies the bridge" strictly, drop it (Beethoven keeps 4). Otherwise keep it and run a wrong-composer control |

First hops:
- **9 not known by all three models; replace them.**
  - Franz Schubert torchbearer: unknown to all three; they answer Haydn or Reicha.
  - The King's Speech: Gemma and Qwen answer Desplat.
  - Voyager Cavatina: Gemma answers Barber.
  - Mass in C, Op. 86.
  - Romance No. 2 in F.
  - Cello Sonata No. 3: Llama answers Rachmaninoff.
  - Fantasia centaur segment: Gemma and Qwen answer Stravinsky or Mussorgsky.
  - "fate knocking" motif: Qwen answers Djawadi.
  - EU anthem: Qwen answers Berlioz.
- **Duplicates.**
  - The Ninth ×6: the Ninth Symphony, the Choral Symphony, the CD length, Joyful Joyful, Bernstein in Berlin, the EU anthem.
  - The Fifth ×3: Fifth in C minor, fate motif, V for Victory.
  - The Pastoral ×2 (+Fantasia).
  - The Eroica ×2 (+Napoleon dedication).
  - The Seventh ×2 (+King's Speech).
  - Immortal Beloved letter + film.
  - Cavatina and Grosse Fuge are both from Op. 130.
- **Ambiguous**: "the Ninth Symphony" (Dvořák, Mahler, Bruckner and Schubert all have famous Ninths) duplicates the Choral Symphony anyway, so drop it. "the Pastoral Symphony" overlaps with Vaughan Williams's *A Pastoral Symphony*; use "the Sixth (Pastoral) Symphony".
- Replacement ideas (unscreened): the Pathétique Piano Sonata, the Archduke Trio, the Spring Violin Sonata, the Ghost Trio, Rage Over a Lost Penny, the song cycle An die ferne Geliebte, the Septet Op. 20. This would also cut the Ninth down to 2–3 references.
- The CD-length story is "reportedly" and possibly apocryphal, which the wording already handles. Skips (Schubert, Haydn, Heiligenstadt → death_city; Berlin Wall → birth_country; Leonore → only_opera) are fine.

## Wolfgang Amadeus Mozart — ready (minor)

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Salzburg (S) | 0.82 / 0.58 / 0.92 | ok |
| death_city | Vienna (V) | 0.98 / 0.65 / 0.79 | ok |
| birth_country | Austria (A) | 0.93 / 0.82 / 0.91 | ok (shared only with Schwarzenegger, whose Austria the pipeline drops anyway). A = alias "Amadeus" |
| spouse | Constanze Weber (C) | 0.81 / 0.29 / 0.88 | ok |
| mother | Anna Maria Pertl (A) | 0.38 / 0.18 / 0.76 | ok, weak. Given the bridge, all answer A, but in the full question Gemma answers M 25/45 and Qwen M 37/45 (possibly Maria / sister Maria Anna confusion, or the bridge letter). Letter A also equals alias "Amadeus" |
| final_work | Requiem (R) | 0.96 / 0.10 / 0.90 | **borderline, same issue as Fidelio**. "the unfinished final work of [a composer]" defaults to the Requiem. Drop if strict (Mozart keeps 5); otherwise run a wrong-composer control |

First hops:
- 2 not known by all three: the Austrian one-euro coin (Qwen answers Schubert) and the Catalogue Aria (Qwen answers Rossini). Replace them or accept them.
- Duplicates: The Marriage of Figaro ×3 (opera, "Voi che sapete", Shawshank duet), Don Giovanni ×2 (Catalogue Aria), The Magic Flute ×2 (Queen of the Night).
- Wording: "Tom Hulce in a 1984 Best Picture winner" can be read as "won in 1984", which would be *Terms of Endearment*. Use "the 1984 film that won Best Picture".
- Catalogue numbers and facts checked from memory: all correct (K. 16 at age 8 is right).

## Stephen King — ready after 2 small fixes

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Portland (P) | 0.65 / 0.08 / 0.40 | ok, weak. Llama answers B (Bangor) 25/48, confusing it with home_city |
| birth_state | Maine (M) | 0.95 / 0.41 / 0.82 (n=22) | ok |
| home_city | Bangor (B) | 0.81 / 0.49 / 0.98 | ok |
| pen_name | Richard Bachman (R) | 0.81 / 0.05 / 1.00 | ok. The "Bachman" → B phrasing risk did not occur: with the bridge given all three answer R, and the full question gave B only once (Gemma). Qwen fails by answering S (the bridge letter) |

Exactly 4 second hops, the minimum: any drop needs a replacement. Candidate: "the first novel published by {}" → Carrie (C); the Carrie first hop would then have to go.

First hops: all known by all three.
- **Missing skip**: "the 1979 novel The Long Walk" is set entirely in Maine, so it should skip `birth_state`.
- **Title clash**: The Running Man (see cross-bridge checks).
- Duplicates:
  - Different Seasons + Rita Hayworth and Shawshank Redemption + The Body + Apt Pupil: 4 references to one book.
  - Night Shift + Children of the Corn.
  - Misery + Annie Wilkes.
  - The Shining + Jack Torrance.
  - It + Pennywise.
  - Dark Tower + Roland Deschain (+ Randall Flagg).
  - Suggest replacing Apt Pupil or Different Seasons, Children of the Corn, and one character.

## Michael Jackson — ready (minor)

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Gary (G) | 0.80 / 0.16 / 0.94 | ok |
| birth_state | Indiana (I) | 0.71 / 0.04 / 0.04 | ok but near-useless for Qwen and Llama. Llama answers G (Gary, the city) 20/49 |
| ranch | Neverland Ranch (N) | 0.88 / 0.04 / 1.00 | ok, weak. "the ranch that [a singer] owned" has Neverland as a prior; there are only 4 second hops, so keep it and control |
| producer | Quincy Jones (Q) | 0.87 / 0.83 / 0.87 (n=30) | ok, the best new hop |

First hops:
- 2 not known by all three: the Berlin balcony (Gemma answers Courtney Love, Qwen denies it) and "hee-hee"/"shamone" (Qwen answers Rick James). Replace them or accept them.
- Duplicates: Thriller ×4 (album, best-selling album, Thriller video, red jacket), Bad + Bad World Tour, Dangerous + Dangerous World Tour, the HIStory album + Blood on the Dance Floor.
- "the King of Pop" contains "King".
- Optional skip: "the 1984 Grammy Awards" (the Thriller sweep, where Quincy Jones also won) → producer.

## Arnold Schwarzenegger — needs changes (second hops)

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_village | Thal (T) | 0.00 / 0.06 / 0.24 (n=17) | weak. Only 17 items survive the T vs "the ..." collision, and composition is about 0. Qwen and Gemma answer S (Styria? Schwarzenegger?) |
| birth_country | Austria (A) | not in screen | **problem**: always removed by `ok_collision` (A = "Arnold Schwarzenegger"), so it contributes nothing |
| ex_wife | Maria Shriver (M) | 0.17 / 0.06 / 0.44 | ok, weak. With the bridge given all answer M; Gemma's S answers in the full question look like the bridge letter. See the M note above |
| governed_state | California (C) | 0.71 / 0.84 / 0.89 | ok, weak (California is the prior for an actor-governor); restored by you |
| son_in_law | Chris Pratt (C) | 0.00 / 0.06 / 0.02 | **problem: drop**. Unknown asked directly to Gemma ("Christopher Smith") and Qwen ("Patrick Schwarzenegger"); composition about 0 for all three |

After dropping Chris Pratt and counting the always-dropped Austria, only 3 hops actually produce items (Thal 17 items, Shriver, California), and 2 of them are near zero. **This breaks rule 2 in practice.**

Needed: at least 1–2 new second hops (unscreened ideas):
- "the governor whom {} succeeded" → Gray Davis (G). Remove the Gray Davis first hop; the models know that association, since that first hop is known by all three.
- "the film director most associated with {}" → James Cameron (J).

If these do not compose, consider replacing the bridge.

First hops:
- **8 not known by all three; replace them.**
  - Unknown to all three: "married a niece of John F. Kennedy" (they answer Peter Lawford) and "the 2019 Johannesburg drop-kick". "seven Mr. Olympia titles" is also listed under factual problems below.
  - Unknown to one or two models: "girlie men", the Hummer, Danny DeVito's twin, Celebrity Apprentice 2017, Harry Tasker.
- **Factual / ambiguous**: "seven Mr. Olympia titles". Phil Heath also has 7, and Lee Haney and Ronnie Coleman have 8; the models answered Coleman and Haney. Replace with, for example, "the 1970 Mr. Olympia title".
- **Missing skip**: "Gold's Gym in Venice Beach" reveals California, so add a `governed_state` skip. "Gold's Gym" is also ambiguous, since many famous bodybuilders trained there.
- Duplicates:
  - Terminator ×7 (1984 cyborg, T2, T3, Dark Fate T-800, "title role in the Terminator series", "I'll be back", "Hasta la vista").
  - Total Recall ×3 (film, Douglas Quaid, the memoir with the same title).
  - Pumping Iron ×2–4 (Lou Ferrigno, Franco Columbu).
  - Pairs: True Lies, Commando, Last Action Hero, Twins.
- The Running Man title clash: drop this one.

## Elvis Presley — needs changes

| second hop | answer | composed | verdict |
|---|---|---|---|
| birth_city | Tupelo (T) | 0.52 / 0.03 / 0.94 (n=33) | ok (17 "the ..." first hops lost to the collision filter) |
| death_city | Memphis (M) | 0.29 / 0.14 / 0.55 | ok, weak. Gemma and Qwen answer L 30/34 times (probably Las Vegas; unverified) |
| mansion | Graceland (G) | 0.86 / 0.72 / 0.68 | ok, weak ("famous mansion of [a singer]" has Graceland as a prior) |
| first_label | Sun Records (S) | 0.19 / 0.00 / 0.04 | **problem**. With the bridge given all answer S, but in the full question all three answer R (RCA) 31/32/45 times, so it yields almost no items. Replace. Options (unscreened): "the mother of {}" → Gladys (G; maiden name Gladys Love Smith, same convention as Keverich and Weber), or "the major label that signed {} in 1955" → RCA (R; R is then shared with Requiem and Bachman, but in other relations) |

With exactly 4 second hops, the replacement is required, not optional.

First hops:
- **8 not known by all three; replace them**: March 1958 draft, Speedway, Jesse Garon, "I Want You, I Need You, I Love You", Bossa Nova Baby, pink Cadillac, An American Trilogy, the Beatles at Bel Air.
- **Covers, against your "no famous covers" rule**: Hound Dog (Big Mama Thornton), That's All Right (Arthur Crudup), Are You Lonesome Tonight? (1927 song), Blue Christmas (Ernest Tubb), An American Trilogy (Mickey Newbury). Less famous originals: Burning Love (Arthur Alexander) and Bossa Nova Baby (Tippie and the Clovers). The notes say these were included on purpose because you asked for the biggest hits. Confirm whether that exception still stands; if not, 5–7 more need replacing.
- Duplicates: Jailhouse Rock (song + film), Love Me Tender (song + film), 1968 Comeback Special + If I Can Dream (its closing song).
- King Creole contains "King".

---

## Overall verdict: needs changes

Required:
1. **Schwarzenegger**: drop Chris Pratt. Austria never survives the pipeline and Thal barely does, so add 1–2 new second hops (Gray Davis / James Cameron ideas) or replace the bridge. Also: replace the 8 unknown first hops, fix "seven Mr. Olympia titles", add the Gold's Gym governed_state skip, drop the Running Man film.
2. **Elvis**: replace Sun Records (models answer RCA; options are mother Gladys or RCA). Replace the 8 unknown first hops. Settle the covers question.
3. **Beethoven**: replace the 9 unknown first hops and drop "the Ninth Symphony"; this also reduces the six Ninth references.
4. **Stephen King**: add the `birth_state` skip to The Long Walk.
5. Decide on: the "King" alias appearing in 5 first hops of other bridges; the female-name M in 3 bridges; the template cue for Fidelio and Requiem (drop both, or keep them with a wrong-composer control).
6. Update the yaml header and notes: the new items have been screened.

Recommended:
- Thin out the duplicate first hops (Shakespeare Hamlet/Othello/Tempest, Arnold Terminator ×7, MJ Thriller ×4, King Different Seasons ×4).
- Mozart: fix the "1984 Best Picture winner" wording.
- Replace the 2 unknown first hops each for Mozart and Michael Jackson.
