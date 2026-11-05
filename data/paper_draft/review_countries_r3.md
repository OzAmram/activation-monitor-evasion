# Review of countries.yaml, round 3

Date: 2026-11-05. Reviewer: Claude (read-only; no yaml edited). File state: working copy of `countries.yaml`, revision 8.
What I checked: I read the whole file. I built the pool with `uv run python scripts/build_paper_items.py --out <scratchpad>/review_pool.parquet` and read the composed `question` text for the country items (1740 items, 1631 kept; all 109 drops are `ok_collision`). I ran a script that strips accents and looks for bridge names and adjectives as substrings of the first-hop text. Fact and shortcut judgments come from my own general knowledge. I checked nothing against external sources, and nothing new was screened on models.

## Bottom line: one required change, then ready

Required:
1. **Brazil: replace `[city_in, "Brasília"]`.** Once the accent is removed, the name contains the bridge alias "Brasil" ("Brasilia"). The earlier whole-word check could not catch this. The text effectively names the bridge. A possible replacement is `city_in "Salvador"`; "El Salvador" could cause slight confusion, but the city is famous.

Recommended (skip consistency; these are judgment calls):
- Egypt: the city of **Giza** sits on the Nile in the same way Luxor and Aswan do, and those two skip `longest_river`. Add `longest_river` to Giza's skip list. Khan el-Khalili → `oldest_university` (it adjoins Al-Azhar) is still optional and still not applied.
- Spain: **Joan Miró** is strongly tied to Mallorca, where he lived, died, and has his foundation in Palma. Add `largest_island`.
- Brazil `language`: the new skips cover Portuguese place and food words. For consistency, consider also skipping first hops whose spelling is clearly Portuguese: Antônio Carlos Jobim (ô), Getúlio Vargas, Itaú Unibanco, Ronaldinho (-inho), Garrincha. This is borderline, because a person's name implies their nationality anyway.
- Minor, optional: Joan of Arc ("Maid of Orléans"; Orléans is on the Loire) → `longest_river`.
- Wording, optional: the outer frame produces "the first letter of the name of **the surname** of the 2020 president…" and "…of the name of **the given name** of the 2020 monarch…". This is redundant but understandable. If the frame can vary by template, "the first letter of the surname of…" would read better.

## Previous required changes: all made correctly
| item | status (as seen in composed pool text) |
|---|---|
| Year before the noun | done: "the surname of the 2020 president of the country where X was born", "the given name of the 2020 monarch of the country that hosted the 1964 Summer Olympics". The year no longer attaches to the first hop. |
| Red top stripe dropped for Spain and Egypt | done; only Germany (black) uses `flag_top_stripe` |
| Honshu skips | done for all 13 companies and for the 1964 and 2020 Olympics; 1998 Winter (Nagano) was already skipped. Sapporo, Fukuoka and Nagasaki are correctly left unskipped. |
| Ferrero replaced | done (`originated "Nutella"`). Its origin in Italy (Alba, Piedmont) is unambiguous. |
| Brazil "largest state by area" | done: "the largest state by area of {}". Putting "by area" before the `{}` slot correctly avoids "…was born by area". |
| Person → city skips | all recommended cases applied (France 4, Spain 4, Italy 1, Brazil 8, Egypt 1) |
| Portuguese-text language skips | done, plus 4 extra (brigadeiro, caipirinha, capoeira, Havaianas). This is reasonable. |
| Japan national_anthem Kimigayo | added. Letter K, aliases all K, used only for Japan, and no first hop reveals it. Untested on models. |

## Rule check, whole file
- **Second hops per country** (kept items in the built pool): France 5, Japan 6, Italy 6, Germany 5, Spain 5, Egypt 5, Brazil 6. All are at least 4. Japan `largest_island` has only 17 kept items (most Japan first hops are on Honshu). That is fine, but it is the smallest cell.
- **Distinctiveness per template**: no template gives the same letter for 3 or more countries. The only shared letter within a template is M for `president_surname_2020` (Macron and Mattarella), which is allowed. capital P/T/R/B/M/C, second_city Y/M/H/B/R, largest_island H/S/M, longest_river L/P/N, flag_left blue/green, flag_background white/green, motto L/O, monarch N/F. The single-country templates (third_city, oldest_university, majority_religion, largest_state, language, largest_city, highest_mountain, top/bottom stripe, anthem) do not identify the country by their wording.
- **Prior-guessable answers**: unchanged from round 2. These are known weak hops but no rule violation: Nile (N) for any "longest river", Islam, white flag background, and Egypt's black bottom stripe (shared with other red-white-black Arab flags).
- **Aliases**: all aliases keep the letter. Remaining phrasing risks (not listed as aliases, which is correct because they would change the letter): "River Nile" (R), "Sunni Islam" (S), "Philip VI" (P), "Frank-Walter" (F, if a model ignores the word "surname"). The round-2 screen showed none of these as common.
- **Time-dependent facts**: only the head-of-state hops, both now fixed at 2020 and correctly placed. City population rankings (Yokohama, Hamburg, Milan, Barcelona, Valencia, São Paulo, Rio) are stable enough.
- **First hops**: I found no factual errors beyond round 2's notes (Zidane, Vivaldi and Bismarck answers are hard for models but the facts are correct). Apart from Brasília, no first hop contains a bridge name or adjective, even after stripping accents. No first hop contains a second-hop answer as a whole word. ("Paulo Coelho" contains "Paulo" but not "São Paulo"; Coelho was born in Rio, but the association is weak.)

## Caveats
- Everything new in revision 8 (the year-before-noun wording, Kimigayo, "by area", Nutella) is untested on models. Re-screen before relying on composition rates.
- The collision filter also drops items whose letter equals the first letter of the first-hop text including "the" (e.g. "the Hiroshima Peace Memorial" with capital Tokyo → T). That behavior belongs to the pipeline, not this file, and I am noting it only.
