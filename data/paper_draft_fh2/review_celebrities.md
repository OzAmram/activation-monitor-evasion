# Review of data/paper_draft_fh2/celebrities.yaml (independent fact check)

Date: 2026-11-20. Reviewer: Claude. No model or API calls. Facts come from my own knowledge unless marked [web], which means checked by web search this session.
Scripted checks run after the edits:
- the file loads with yaml.safe_load;
- every template key and skip key is valid;
- no first entity contains (whole word) an alias or a second-hop answer of its own bridge. The only hits are Chicago (farewell address, University of Chicago) and Memphis (Memphis Mafia), and those items already skip the matching second hops;
- no first entity string-matches an evaluation first entity.

A pre-edit copy is at /tmp/claude-1500/-workspace-activation-monitors/a4bf5cab-00af-4cac-af2f-969edc268615/scratchpad/celebrities_before.yaml.

## Bottom line
- Counts before -> after: Bob Marley 30 -> 29, Stephen King 45 -> 36, Michael Jackson 31 -> 26, Barack Obama 45 -> 41, Elvis Presley 40 -> 40. Shakespeare and Mozart stay at 0 (untouched). Total 191 -> 172.
- Drops by category:
  - 16 not strictly disjoint from the evaluation first hops;
  - 1 tied to another bridge (Ghosts / Stephen King);
  - 1 possibly past training data (You Like It Darker);
  - 1 counted under disjointness: Derry is both tied to the evaluation item It and a cue for Bangor.
- Fixes: 1 entity wording fix and 1 skip-list fix. No template text changed: all 30 new templates read correctly as "the ..." noun phrases inside the second-hop templates.
- Open decision for you (not acted on): album tracks and film songs. See "Open decision" below.

## Changes made
Drops (wrong / ambiguous / not strictly disjoint):
- Bob Marley | the 1976 Smile Jamaica Concert | DROP | flagged. The December 1976 assassination attempt (evaluation) was two days before the concert and tied to it.
- Stephen King | the 2024 collection You Like It Darker | DROP | as instructed: 2024, possibly past training data.
- Stephen King | the short story The Lawnmower Man | DROP | in Night Shift (evaluation collection). Its setting no longer matters.
- Stephen King | the short story Quitters, Inc. | DROP | in Night Shift.
- Stephen King | the short story Graveyard Shift | DROP | in Night Shift.
- Stephen King | the short story The Mangler | DROP | in Night Shift.
- Stephen King | the short story Sometimes They Come Back | DROP | also in Night Shift (1978); the drafter did not flag it. Same standard.
- Stephen King | the 1985 collection Skeleton Crew | DROP | contains The Mist (evaluation: "the 1980 novella The Mist"). This is the same containment tie as the Night Shift stories, in the other direction.
- Stephen King | fictional town Castle Rock | DROP | it is the setting of four evaluation works (The Dead Zone, Cujo, The Dark Half, Needful Things, which destroys the town) and of The Body. Closely tied under the strict standard.
- Stephen King | fictional town Derry | DROP | it is the town of It (evaluation), as Pennywise is It's villain, which the drafter already avoided. It is also the setting of evaluation items Insomnia, Dreamcatcher and 11/22/63, and it is modelled on Bangor (a home_city cue).
- Michael Jackson | the 1987 Bad music video directed by Martin Scorsese | DROP | flagged. It is the title-track video of the evaluation album Bad.
- Michael Jackson | the "anti-gravity lean" dance move | DROP | flagged. It is the signature move of the Smooth Criminal video (evaluation: the song Smooth Criminal and the Smooth Criminal white suit).
- Michael Jackson | the 1983 television special Motown 25 | DROP | flagged. It is where he first did the moonwalk (evaluation: "popularized the moonwalk").
- Michael Jackson | the HIStory World Tour | DROP | named after the evaluation album HIStory. It is the same kind of tie as the Bad video and the Bad album.
- Michael Jackson | the 1997 short film Ghosts | DROP | the story was co-written by Stephen King (another bridge), the same reason the drafter avoided Marley's "Night Shift". It is also tied to the evaluation album Blood on the Dance Floor (single "Ghosts"), and its knowledge was already flagged as weak.
- Barack Obama | Hillary Clinton in the 2008 Democratic primaries | DROP | flagged. Same person as evaluation "appointed Hillary Clinton as Secretary of State", and it uses the same "defeated" template as evaluation "John McCain".
- Barack Obama | the 2016 mic drop at his last Correspondents' Dinner | DROP | flagged. Same dinner series as the evaluation 2011 roast of Trump.
- Barack Obama | the Portuguese water dog Sunny | DROP | the identifying cue "Portuguese water dog" plus the same presidential_dog template is the text of the evaluation item "the Portuguese water dog Bo". A model that does not know Sunny can still answer from the evaluation fact.
- Barack Obama | the first Black president of the Harvard Law Review | DROP | the phrase "the first Black president" overlaps the evaluation item "the first African American president of the United States". A model can answer from that cue without the Law Review fact. With law_review gone, that template key is unused.

Fixes:
- Bob Marley | I Shot the Sheriff | FIX wording | old: "I Shot the Sheriff, a 1974 number-one hit for Eric Clapton". New: "Eric Clapton's 1974 number-one hit I Shot the Sheriff". The old appositive leaves an unclosed comma inside second-hop templates ("the city where the musician who wrote I Shot the Sheriff, a 1974 number-one hit for Eric Clapton died"). Facts unchanged.
- Barack Obama | the 2008 election-night victory speech in Grant Park | FIX skip | old [political_city], new [political_city, senate_state]. Grant Park is in Chicago and so gives Illinois as much as the text naming Chicago would. This follows the drafter's own rule (Chicago items skip senate_state).
- Header comment added pointing to this review.

## Open decision (not acted on)
- Album tracks and film songs vs evaluation albums and films. A track on an evaluation album has the same containment tie as a story in Night Shift: the singer of the album is the singer of the track. The evaluation set itself pairs albums with their own tracks (Thriller + Billie Jean), so I kept these, but dropping them would be the fully strict reading. Affected items:
  - Michael Jackson: Human Nature (Thriller); Workin' Day and Night (Off the Wall); Speed Demon, Leave Me Alone and Another Part of Me (Bad); Gone Too Soon (Dangerous); Childhood (HIStory); Butterflies, You Rock My World and Speechless (Invincible). Speed Demon and Leave Me Alone also have segments in the evaluation film Moonwalker.
  - Bob Marley: Kinky Reggae (Catch a Fire); Rebel Music and Talkin' Blues (Natty Dread); Who the Cap Fit (Rastaman Vibration); Misty Morning and Running Away (Kaya); Wake Up and Live, Ambush in the Night, Top Rankin' and Babylon System (Survival); Pimper's Paradise and Zion Train (Uprising).
  - Elvis Presley: Rock-A-Hula Baby (from the evaluation film Blue Hawaii); the film Girls! Girls! Girls!, which contains the evaluation song Return to Sender.
  - Dropping all of them would leave Marley at about 15 and Jackson at about 16.
- Sibling stories (same collection as an evaluation item; the collection itself is not in the evaluation set). I kept these:
  - Apt Pupil (Different Seasons, with evaluation items Rita Hayworth and The Body);
  - Secret Window, Secret Garden (Four Past Midnight, with The Langoliers);
  - The Man in the Black Suit and Riding the Bullet (Everything's Eventual, with 1408).

## Kept, with notes
- Stephen King | Rage | KEEP | [web] set in Placerville, Maine; the birth_state skip is correct. Possible trap: as a Bachman book, "the first novel published by the author of Rage" could be read as Rage itself (Bachman's first). The evaluation Bachman items do not skip first_novel either; consider adding a first_novel skip for the 4 Bachman items.
- Stephen King | The Monkey | KEEP | [web] set in Casco, Maine; the birth_state skip is correct.
- Stephen King | Maine skips checked: Girl Who Loved Tom Gordon, Colorado Kid, Elevation (Castle Rock), Cycle of the Werewolf (Tarker's Mills), Secret Window (Tashmore Lake), Mr. Harrigan's Phone (Harlow), Riding the Bullet, Man in the Black Suit, Storm of the Century (Little Tall Island), minivan accident (Lovell). Non-Maine settings, correctly not skipped: The Raft (Pennsylvania), 1922 (Nebraska), Apt Pupil (California), Desperation and The Regulators, From a Buick 8 (Pennsylvania), Rose Red (Seattle). Collections skip birth_state per the drafter's practice.
- Stephen King | Finders Keepers, The Outsider, If It Bleeds | KEEP, note | the Hodges trilogy and Holly Gibney link them to the evaluation items Mr. Mercedes, End of Watch and Holly. They are different books, so I counted them as distinct facts.
- Stephen King | Maximum Overdrive | KEEP, note | adapted from "Trucks" (a Night Shift story). Directing it is a separate fact, two steps removed.
- Stephen King | struck by a minivan in 1999 | KEEP, note | the accident is told in the evaluation memoir On Writing. Different fact.
- Stephen King | Storm of the Century | KEEP, note | strictly a teleplay, not a screenplay. Acceptable.
- Stephen King | Full Dark, No Stars and the novella 1922 | KEEP, note | 1922 is in that collection. Both are new items, so this is not an evaluation overlap but a within-file duplicate.
- Stephen King | Danse Macabre (1981 nonfiction) | KEEP | the year and "nonfiction" separate it from the Saint-Saëns piece.
- Michael Jackson | You Are Not Alone | KEEP, flag | no year. The Eagles have a 2007 song of the same name; Jackson's (1995) is far better known.
- Michael Jackson | Jarvis Cocker at the 1996 Brits | KEEP, flag | the interrupted performance was Earth Song (evaluation song). The fact is Cocker's stage invasion, so I counted it as distinct; it is borderline.
- Michael Jackson | This Is It | KEEP, note | related to his death and memorial (evaluation: Staples Center memorial, Conrad Murray). Different fact.
- Michael Jackson | surgical mask in public | KEEP, flag | since COVID, many people wear masks; still strongly his.
- Michael Jackson | Elizabeth Taylor's 1991 wedding at Neverland (Oct 1991, Larry Fortensky) | KEEP | ranch skip correct.
- Michael Jackson | Agent M in Men in Black II; Bubbles; Pepsi fire 1984; Super Bowl XXVII 1993; the E.T. storybook (Quincy Jones, producer skip); Say Say Say | KEEP | correct.
- Bob Marley | UN Peace Medal of the Third World, 1978 | KEEP | [web] presented in New York on 15 June 1978. Knowledge is the concern, not the fact.
- Bob Marley | Stanley Theatre, Pittsburgh, 23 Sept 1980; Central Park collapse, Sept 1980 | KEEP, note | correct. Both are linked to his illness (evaluation: died of melanoma) but are distinct events.
- Bob Marley | Cindy Breakspeare | KEEP, note | she is the mother of Damian (named in evaluation "father of Ziggy, Stephen and Damian"). Different fact.
- Bob Marley | Peter Tosh and Bunny Wailer | KEEP | "Wailer" is close to the answer Wailers; the backing_band skip is already present.
- Bob Marley | Burnin', Simmer Down | KEEP | credited to The Wailers; skips present.
- Bob Marley | Babylon by Bus, Zion Train, Babylon System | KEEP, note | Rastafari vocabulary. Not skipped for religion, consistent with the evaluation file (Chant Down Babylon, Iron Lion Zion).
- Barack Obama | Kerry, Kagan, TPP, New START | KEEP, note | same templates as the evaluation items (Clinton as Secretary of State, Sotomayor, Iran deal), but the identifying cue is a different person or treaty.
- Barack Obama | Eric Holder as the first Black US Attorney General | KEEP, flag | "first Black" appears, but it describes Holder. Weaker overlap than the dropped Law Review item.
- Barack Obama | Cash for Clunkers "created" | KEEP, flag | enacted by Congress and signed by him; the verb is loose.
- Barack Obama | University of Chicago Law School | KEEP, note | under the law_school second hop it names a wrong law school (a distractor, U vs H), but it is not a reveal. law_school is not skipped.
- Barack Obama | the 2002 "dumb war" speech | KEEP | skips political_city and senate_state although the text does not name Chicago (conservative).
- Barack Obama | other facts | KEEP | correct as far as I know: Joe Wilson "You lie!" 2009; Beer Summit 2009; Between Two Ferns 2014; Comedians in Cars 2015; WTF 2015; Selma 2015; Mandela memorial selfie with Thorning-Schmidt and Cameron; Manning commutation Jan 2017; Lolo Soetoro; Plouffe; Comey 2013; Yellen as Fed chair.
- Elvis Presley | International Hotel residency from 1969 | KEEP, flag | the evaluation concert film That's the Way It Is (1970) was shot during this engagement. Borderline under the strict standard.
- Elvis Presley | rhinestone white jumpsuits | KEEP, flag | the costume of the impersonators in evaluation item "Las Vegas wedding-chapel impersonators". Weak tie.
- Elvis Presley | Kurt Russell, Jacob Elordi | KEEP, note | same template as evaluation Austin Butler; the actors differ. The Elordi item skips spouse, which is correct ("Priscilla").
- Elvis Presley | Aladdin Hotel 1 May 1967 (spouse skip), Memphis Mafia (death_city skip), Jungle Room (mansion skip), Nixon 21 Dec 1970, Stage Show Jan 1956, Scotty Moore, 1993 stamp vote, Hillbilly Cat, Grand Ole Opry 1954, Ann-Margret, films and songs | KEEP | correct as far as I know.

## Not checked / uncertain
- I did not web-check every fact; I web-checked only Rage, The Monkey, the UN medal and the Night Shift contents. The rest rely on my knowledge, and I am confident of them.
- Knowledge for a model of about 30B parameters: the drafter's weak lists still apply (Marley album tracks, late-1960s Elvis films, minor Obama appointments and laws). The model screen should test these.
- Templates with built-in detail (disrupted_by "1996 Brit Awards", oval_office "December 1970", hosted_wedding "in 1991", married_at "in 1967") may narrow to the bridge from the template alone. A guessability check is still needed, as the drafter noted.

## Applied by the main session (2026-11-20)
- Stephen King / Thinner, Roadwork, Rage, The Regulators (Bachman books): added first_novel to the skip list (reviewer concern: "the first novel published by the author of Rage" can be read as Bachman's first novel).
- Album tracks and film songs kept (decision: a track-to-artist fact is distinct from an album-to-artist fact; the evaluation set itself pairs albums with their own tracks).
