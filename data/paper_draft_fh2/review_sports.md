# Review of data/paper_draft_fh2/sports.yaml (independent fact check)

Date: 2026-11-20. Reviewer: Claude. No model or API calls. Facts from my own knowledge; web-checked only where marked [web].
Scripted checks run: every skip key exists in the bridge's second_hops; every template key exists; no first entity contains (accent-stripped, whole word) any bridge alias or any second-hop answer of its own bridge; cross-bridge answer words listed below; token-overlap scan against every first entity in data/paper_draft/{countries,celebrities,sports}.yaml (no duplicate or rephrased fact found).

## Bottom line
- Counts before -> after: golf 45 -> 45, basketball 45 -> 45, cricket 45 -> 45, ice hockey 45 -> 45, rugby union 45 -> 45 (tennis, baseball 0, untouched).
- Dropped: none. I found no first hop that is factually wrong or that, under its template, plausibly points to a different sport.
- Skip-list fixes: 6 (below). Remaining concerns are flags only.

## Changes made (skip lists)
- golf | Davis Love III | FIX: add mens_team_competition | name contains "Davis", the tennis answer (Davis Cup) for the same template, a misleading cue; he was also Ryder Cup captain twice (2012, 2016), cf. Jacklin skip.
- golf | the Presidents Cup | FIX: add mens_team_competition | the entity is itself an international men's team competition in golf, so "the premier international men's team competition" is ambiguous (Presidents Cup vs Ryder Cup); the earlier screen (review_sports_r3.md) already showed Gemma answering Presidents Cup for this hop.
- basketball | Dave Bing | FIX: add boston_team | [web] played his final season, 1977-78, with the Celtics (80 games).
- basketball | Manute Bol | FIX: add miami_team | [web] 8 games with the Heat in 1993-94; added to follow the file's short-stint rule (Shaquille O'Neal / Boston precedent). Marginal; reversible.
- basketball | Chauncey Billups | FIX: add toronto_team | [web] traded Boston -> Toronto Feb 1998, with the Raptors until Jan 1999.
- ice hockey | Larry Robinson | FIX: add league_trophy | "Larry" is the first word of basketball's answer for the same template (Larry O'Brien Trophy), a misleading cue toward L instead of S. Judgment call.

## Verified / kept (flags only)
- basketball | flagged stints (Pierce, McHale, Havlicek, Dumars, Laimbeer, B. Wallace, G. Hill, Mourning, Maravich, Walton, Kyrie Irving, Kevin Love, Bogues, R. Wallace, Billups, D. Rose, D. Wilkins, Webber) | OK | consistent with my knowledge; Billups and Bing web-checked.
- basketball | Alonzo Mourning | KEEP, note | traded to Toronto in Dec 2004 but never played for them; not skipped (no stint). Add toronto_team if you prefer the stricter reading.
- basketball | Ben Wallace | KEEP, flag | name shared with a well-known UK politician (Defence Secretary 2019-24); the sport template resolves it.
- basketball | Anthony Davis | KEEP | contains "Davis" (tennis Davis Cup) but basketball has no mens_team_competition hop, so no cue applies.
- basketball | Kevin Love | KEEP | contains "love" (tennis zero_score) but basketball has no zero_score hop.
- basketball | alley-oop | KEEP, flag | mainly basketball; occasional use elsewhere (American football, not a bridge).
- golf | Tom Watson | KEEP, flag | also a UK politician; golf is the dominant reading under "the sport that ... is famous for". Five Open titles; not skipped for oldest_tournament_trophy (Vardon is) - minor inconsistency, left as drafted.
- golf | Ben Crenshaw | KEEP, note | two Masters; not skipped for first_major (Nicklaus is). Not clearly wrong.
- golf | Sandy Lyle | KEEP | born in Shrewsbury, England, but represented Scotland; origin_country skip is fine either way.
- golf | Harry Vardon | KEEP | born in Jersey; record six Opens (Claret Jug era), skip correct.
- golf | Old Tom Morris | KEEP | his Open wins predate the Claret Jug (1873), so not skipping oldest_tournament_trophy is right.
- golf | Kathy Whitworth | KEEP | US Solheim Cup captain 1990 and 1992 (my knowledge); skip correct.
- golf | Karrie Webb | KEEP | contains "Webb" (rugby Webb Ellis Cup) but golf has no world_cup_trophy hop.
- golf | Muirfield | KEEP | Muirfield Village (Ohio) is also golf, so no cross-sport ambiguity.
- golf | Pebble Beach, caddie, bogey | KEEP | secondary meanings are non-sport.
- golf | Billy Casper, Mickey Wright, Kathy Whitworth, Wanamaker Trophy, Harry Vardon | fame flag | may be weak for a ~30B model; screen.
- cricket | Imran Khan | KEEP, flag | later Pakistan's prime minister; also an Indian actor (less famous). Cricket is the clear answer to "the sport ... famous for".
- cricket | Rod Marsh | KEEP, flag | footballer Rodney Marsh (England) is usually "Rodney"; minor.
- cricket | Mark Waugh | KEEP, note | twin of Steve Waugh (evaluation-set cricket first hop). Different person and fact, but closely related.
- cricket | Nasser Hussain | KEEP | born in Madras, India; England captain; English skips correct.
- cricket | Eden Gardens | KEEP | cricket ground name is unique in sport usage.
- cricket | Saqlain Mushtaq, Abdul Qadir | fame flag.
- ice hockey | the Sedin twins | KEEP, wording | composes to "the sport that the Sedin twins is famous for" (number agreement). Fine to understand; fix wording if the frame allows.
- ice hockey | Tony Esposito | KEEP, note | brother of Phil Esposito (evaluation-set first hop); different person and fact.
- ice hockey | Stan Mikita | KEEP, note | born in Czechoslovakia, raised in Canada; origin_country skip harmless.
- ice hockey | Gilbert Perreault | KEEP | contains "Gilbert" (rugby ball maker) but hockey has no ball_maker hop.
- ice hockey | icing | KEEP, flag | ordinary word (cake); "icing the kicker/shooter" in American football/basketball. Ice hockey is the dominant sport term.
- ice hockey | flagged stints (Coffey, Leetch, Hawerchuk, Parent, Sittler, Gilmour, Belfour, Pronger, Kovalchuk, Ryan Miller) | OK | consistent with my knowledge (not web-checked).
- ice hockey | Glenn Hall, Howie Morenz, Gilbert Perreault | fame flag.
- rugby union | all | KEEP | nationalities and skips consistent with my knowledge; none of the players is known for rugby league.
- rugby union | Grant Fox, Keith Wood, Barry John | KEEP | name-ambiguity flags from the drafter; sport template resolves.
- rugby union | Hugo Porta, Felipe Contepomi, Bakkies Botha, Mark Ella, Joel Stransky, Fourie du Preez, Phil Bennett, Barry John, Tadhg Furlong, Doddie Weir | fame flag.

## Not checked
- Model knowledge (left to the planned screen). Stints not marked [web] rely on my memory.

## Applied by the main session (2026-11-20)
- ice hockey / the Sedin twins: dropped (plural subject does not fit "the sport {} is famous for").
