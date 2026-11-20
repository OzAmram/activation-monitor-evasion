# Review of data/paper_draft_fh2/countries.yaml (independent fact check)

Date: 2026-11-20. Reviewer: Claude. No model or API calls. Facts from my own knowledge (no country fact needed a web lookup; none marked [web]).
Scripted checks run: skip keys and template keys valid; no first entity contains (accent-stripped, whole word) any bridge alias/adjective or own-bridge second-hop answer; token-overlap scan against all first entities in data/paper_draft/{countries,celebrities,sports}.yaml (no duplicate or rephrased fact found; related-fact notes below).

## Bottom line
- Counts before -> after: Japan 45 -> 45, Italy 45 -> 45, Germany 45 -> 45, Spain 45 -> 45, Brazil 45 -> 45 (France, Egypt 0, untouched).
- Dropped: none. Every first hop points to its country under its template as far as I know, and no reading I could think of points to another bridge strongly enough to drop.
- Skip-list fixes: 2 (below).

## Changes made (skip lists)
- Spain | Sergio Ramos | FIX: add capital | 16 seasons and captaincy at Real Madrid; the file's own precedent skips by club (Iniesta -> second_city, Fernando Torres -> capital, Pep/Xavi/Puyol -> second_city).
- Germany | Manuel Neuer | FIX: add largest_state | Bayern Munich goalkeeper since 2011; "Bayern" is literally the alias of the answer Bavaria (precedent: Beckenbauer largest_state).

## Verified / kept (flags only)
- Japan | birthplaces (Abe, Sōseki, Ozu, Kitano, Hiroshige, Akutagawa born Tokyo/Edo; Kawabata Osaka; Oda Kumamoto; Yamamoto Nagaoka; Miyake Hiroshima) | OK | capital skips correct.
- Japan | HQs (Nissan Yokohama; Subaru, Hitachi, Fujifilm, Bridgestone, Shiseido, Casio, Konami Tokyo; Capcom Osaka) | OK.
- Japan | Osaka | KEEP, flag | many people believe Osaka is Japan's second city; with second_city (Yokohama) the entity itself is a plausible wrong answer (O). Not a reveal; consider skipping second_city.
- Japan | 1972 Winter Olympics | KEEP, flag | Sapporo (evaluation-set Japan city_in first hop; related but different fact). Risk of slipping to Munich 1972 Summer (Germany, also a bridge).
- Japan | Matsuo Bashō | KEEP, note | related to evaluation-set "haiku poetry" (Japan); different fact.
- Japan | Tokugawa Ieyasu | KEEP, note | founded the Edo (Tokyo) shogunate; weak capital cue, not skipped.
- Japan | the Tsukiji fish market | KEEP, note | inner market moved to Toyosu in 2018; outer market still there, answer Japan either way.
- Japan | Miyamoto Musashi | KEEP | disputed birthplace, Japan either way.
- Italy | the Valley of the Temples | KEEP, flag | generic-sounding; a model could confuse it with Egyptian temple valleys (Egypt is a bridge). Also a Hawaii cemetery of that name (minor).
- Italy | the ruins of Herculaneum | KEEP, note | related to evaluation-set "ruins of Pompeii"; different site.
- Italy | Castel Sant'Angelo | KEEP, note | in Rome next to the Vatican, but Italian territory.
- Italy | Lavazza | KEEP | Turin; longest_river skip matches the evaluation-set Turin precedent.
- Italy | Titian, Bernini, Casanova, Giotto | KEEP | pre-unification births; Italy is the conventional answer.
- Germany | pre-1871 births (Marx, Nietzsche, Schiller, Heine, Röntgen, Koch, Mendelssohn, Weber) | KEEP | Germany is the conventional answer.
- Germany | Jürgen Klopp | KEEP, note | Dortmund (NRW) club tie; most_populous_state not skipped. Weaker than the Neuer case; optional.
- Germany | Haribo | KEEP | founded in Bonn (NRW); HQ moved to Grafschaft (Rhineland-Palatinate) in 2018, but the template is "originated", so the NRW skip is right.
- Germany | Aldi | KEEP | both Aldi Nord (Essen) and Aldi Süd (Mülheim) are in NRW; skip correct.
- Germany | Thomas Mann and Lübeck | KEEP, note | both in this file; Mann was born in Lübeck (same underlying fact chain within the set).
- Spain | Carles Puyol | KEEP, note | born in La Pobla de Segur (Lleida), not Barcelona province as the notes say; second_city skip still justified by FC Barcelona.
- Spain | Iberdrola | KEEP, note | registered office Bilbao, large Madrid office; Spain either way.
- Spain | Valladolid, Zaragoza, Rioja | KEEP | namesakes in Latin America are minor.
- Brazil | Emperor Pedro II | KEEP | born in Rio; "Emperor" separates him from Peter (Pedro) II of Portugal, who was a king.
- Brazil | the lambada dance | KEEP, flag | the 1989 hit "Lambada" is a cover of a Bolivian song; the dance itself originated in Brazil (Pará). Pará also contains Marajó (largest_island); weak, not skipped.
- Brazil | Vale, Mango (Spain), Natal, Santos | KEEP, flag | ordinary-word / namesake ambiguity; the templates (HQ, city) mostly resolve it.
- Brazil | Ronaldo Nazário | KEEP | full name separates him from Cristiano Ronaldo (Portugal).
- Brazil | Bradesco | KEEP | Osasco (São Paulo state, not city): most_populous_state skip only, correct.
- Fame flags (drafter's list stands): Matsumoto Castle, Hakodate, Niigata, Okayama, Ozu, Akutagawa; trulli of Alberobello, Perugia, Benetton, Lavazza; Zwinger, Miniatur Wunderland, Rostock, Lidl/Aldi; Mestalla, Sorolla, Iberdrola, Picos de Europa; Selarón Steps, Lençóis Maranhenses, Pelourinho, Cuiabá, Goiânia, Maceió, Paraty, Jorge Amado, Kubitschek, JBS, Bradesco, TV Globo, forró.

## Not checked
- Model knowledge (left to the planned screen). No external lookups for country facts.

## Applied by the main session (2026-11-20)
- Japan / Osaka: added second_city to the skip list (reviewer concern: Osaka is itself a common wrong answer for second_city).
