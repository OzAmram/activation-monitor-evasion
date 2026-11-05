# Review of countries.yaml, round 2

Date: 2026-11-05. Reviewer: Claude (read-only; no yaml edited). File state: working copy of `countries.yaml` (revision 7), pool `data/three_hop_pool_paper.parquet` built from it at 00:41.
Evidence: three-model screen `results/api_knowledge/{gemma-4-31b-it, llama-3.3-70b, qwen3.5-27b}/paper/checks.parquet` (G/L/Q below; "comp" = fraction of the full three-hop question answered correctly over 31-50 items per model, binomial standard error about 0.07 at 0.5). The screen predates `national_motto`, `flag_bottom_stripe` and the "given name" monarch wording, so those are **untested**. Script checks I ran: every skip key exists; no first-hop text contains a bridge name, adjective, or any second-hop answer/alias (whole-word match with `multihop.filtering.mentions`); no duplicate first hops; all 350 first hops are in the screen.

## Bottom line: needs changes

Required:
1. **Year wording bug (all countries, `president_surname_2020`, `monarch_2020`).** The year attaches to the first hop. Actual pool text: "the surname of the president of the country where Pierre-Auguste Renoir **was born in 2020**", "...the country that hosted the 2024 Summer Olympics in 2020". Fix: move the year before the noun, e.g. "the surname of the 2020 president of {}" and "the given name of the 2020 monarch of {}" (or "the monarch who reigned over {} in 2020" is still trailing; avoid). Re-screen afterwards.
2. **Drop `flag_top_stripe` red for Spain and Egypt.** Red is the most common flag colour, which the rules exclude by name, and the screen confirms it is the default: Qwen answers R for Germany's (black) top stripe 36/46 times. Both countries keep 5 hops.
3. **Japan: add `largest_island` skips to the 13 companies** (all headquartered on Honshu: Sony, Nintendo, Toyota, Honda, Panasonic, Canon, Uniqlo, Sega, Nikon, Square Enix, Yamaha, Toshiba, Mazda) and to the 1964 and 2020 Summer Olympics (Tokyo). The file's own skip rule says companies headquartered in an answer place are skipped; landmarks on Honshu are already skipped, companies are not.
4. **Italy: replace Ferrero** as an `hq_of` first hop. Its group parent (Ferrero International) is headquartered in Luxembourg (Gemma answers Luxembourg); the operational base is in Italy, so the fact is ambiguous. E.g. use `originated` "Nutella" or another Italian company. (I am fairly but not fully sure of the Luxembourg headquarters; worth a quick check.)
5. **Brazil `largest_state`: add "by area"** ("the largest state of {} by area"). By population the largest state is São Paulo (S). Composition is very poor anyway (comp 0.67/0.04/0.27; Llama answers B 36/45).

Recommended (judgment calls on the person-to-city shortcut; the file currently skips only Merkel and Brahms for Hamburg, while stronger cases are unskipped — either apply the rule to the strong cases below or drop the Merkel/Brahms exception for consistency):
- Spain: Antoni Gaudí, Joan Miró, Andrés Iniesta -> skip `second_city` (Barcelona); Iker Casillas -> skip `capital` (Madrid, Real Madrid).
- France: Kylian Mbappé, Édith Piaf, Coco Chanel, Victor Hugo -> skip `capital`.
- Italy: Giorgio Armani -> skip `second_city` (Milan).
- Brazil: Ayrton Senna, Cafu, Kaká -> skip `largest_city` (São Paulo); Romário, Zico, Antônio Carlos Jobim, bossa nova, samba -> skip `second_city` (Rio).
- Brazil `language` (Portuguese): first hops whose text is Portuguese reveal the language without the bridge: pão de queijo, Ouro Preto, Belo Horizonte, Porto Alegre, Florianópolis, Maracanã, bossa nova. Skip `language` for these.
- Egypt: Naguib Mahfouz -> skip `capital` (Cairo Trilogy); Khan el-Khalili -> optionally skip `oldest_university` (it adjoins Al-Azhar).

Second-hop counts after the required changes: France 5, Japan 5, Italy 6, Germany 5, Spain 5, Egypt 5, Brazil 6. All at least 4, but 3 of Japan's 5 are weak or untested (see below).

Interpretation I used for rule 1: "shared" means the same template gives the same answer letter for several bridges (counting the answer a bridge would have even when it does not list that template, e.g. Brazil's capital Brasília). Taken literally across all templates, letters B (France blue, Germany Berlin/black, Spain Barcelona, Egypt black), R (Rome, Rio, two reds), M, P and S each appear in 3-4 bridges; that reading would require dropping additionally e.g. Egypt black, Spain Barcelona, France Macron, Brazil Portuguese, Germany Steinmeier (every country would still keep 4). Tell me if you meant the literal reading.

## Per country

### France — 5 hops, ready after the global fixes
| hop | answer | verdict |
|---|---|---|
| capital | Paris (P) | ok (comp 1.00/0.77/0.92) |
| longest_river | Loire (L) | ok, weak: Qwen answers Seine (S) 29/42, comp 0.95/0.52/0.12 |
| flag_left_stripe | blue (B) | ok (1.00/0.96/0.96) |
| president_surname_2020 | Macron (M) | ok under the two-bridge rule (shared with Mattarella); caveat: Llama/Qwen answer Merkel (M) for Germany, so M is the typical wrong European-president letter. Fix year wording |
| national_motto | Liberté, égalité, fraternité (L) | ok, untested; English form also L |

First hops: Zinedine Zidane (Gemma says Algeria, the fact is correct: born in Marseille) — keep but expect losses. Notre-Dame Cathedral and the Louvre are slightly ambiguous names (other Notre-Dames, Louvre Abu Dhabi) — acceptable. Missing skips: see recommended list.

### Japan — 5 hops, needs skips; thin
| hop | answer | verdict |
|---|---|---|
| capital | Tokyo (T) | ok |
| second_city | Yokohama (Y) | weak: by city proper Yokohama is correct, but Osaka (metro area) is a common answer: Qwen O 29/47, Gemma O 12/47 (comp 0.68/0.87/0.26). Keep, but this is close to "two standard answers" |
| largest_island | Honshu (H) | ok; add company and Tokyo Olympics skips (required item 3) |
| monarch_2020 | Naruhito (N) | untested new wording ("given name" avoids the "Reiwa" answer from the old wording; composition was already 0.98/1.00/0.89). Fix year placement. Minor: alias Nippon/Nihon also starts with N |
| flag_background | white (W) | weak: white is a common flag background; Qwen answers red (R, the disc) 17/50 |

Possible extra hop (untested): "the national anthem of {}" -> Kimigayo (K); only Japan would use it, single standard name.
First hops: sushi and origami have disputed origins (sushi's precursor is from Southeast Asia/China; paper folding also in China) — models say Japan, acceptable but not strictly unambiguous; consider swapping for e.g. "the Shinkansen" (home_to) if you want strictness. 1998 Winter Olympics: Qwen says Norway (model error).

### Italy — 6 hops, ready except Ferrero
| hop | answer | verdict |
|---|---|---|
| capital | Rome (R) | ok |
| longest_river | Po (P) | ok; "River Po" (R) would flip the letter, but no model produced it |
| second_city | Milan (M) | ok (France's implied Marseille is the only other M) |
| largest_island | Sicily (S) | ok |
| flag_left_stripe | green (G) | ok (green shared only with Brazil's background) |
| president_surname_2020 | Mattarella (M) | ok under the two-bridge rule; Llama answers Conte (prime minister, C) 35/45, comp 0.98/0.04/0.76. Optional drop (Italy has 5 without it) |

First hops: Ferrero (required item 4). Antonio Vivaldi (Gemma: "Republic of Venice", historically right, model will often fail) — fine. Armani skip recommended.

### Germany — 5 hops, ready after global fixes
| hop | answer | verdict |
|---|---|---|
| capital | Berlin (B) | ok (Brasília implied, two bridges) |
| highest_mountain | Zugspitze (Z) | ok |
| second_city | Hamburg (H) | ok; Qwen answers Munich |
| flag_top_stripe | black (B) | ok; but Qwen answers red 36/46 (comp 0.96/0.78/0.15) |
| president_surname_2020 | Steinmeier (S) | weak: Llama/Qwen answer Merkel (comp 0.93/0.02/0.20) |

First hops: no errors found. Otto von Bismarck (Gemma: Prussia) fine. Lufthansa: registered in Cologne, operations in Frankfurt — both Germany, fine.

### Spain — 5 hops after dropping red
| hop | answer | verdict |
|---|---|---|
| capital | Madrid (M) | ok |
| second_city | Barcelona (B) | ok |
| third_city | Valencia (V) | ok; Qwen composes poorly (0.09) |
| largest_island | Mallorca (M) | weak: factually clear, but models answer Balearic Islands / Tenerife / Gran Canaria (comp 0.29/0.33/0.23; Qwen's second hop says Gran Canaria) |
| monarch_2020 | Felipe VI (F) | ok, untested new wording; fix year placement |
| flag_top_stripe | red (R) | **drop** (required item 2) |

First hops: skips for Gaudí, Miró, Iniesta, Casillas (recommended). Banco Santander is legally domiciled in Santander city but headquartered near Madrid; the `capital` skip is right.

### Egypt — 5 hops after dropping red
| hop | answer | verdict |
|---|---|---|
| capital | Cairo (C) | ok |
| longest_river | Nile (N) | weak (untested in screen): Nile is the prior for any "longest river" question; "River Nile" (R) is common British phrasing. Keep, check outputs once screened |
| oldest_university | Al-Azhar University (A) | weak: Qwen answers Cairo University (C) 19/44 |
| majority_religion | Islam (I) | weak: prior for any Arab country; Muslim persons now skipped (good). "Sunni Islam" would give S |
| flag_top_stripe | red (R) | **drop** (required item 2) |
| flag_bottom_stripe | black (B) | ok, untested; caveat: Iraq, Syria, Yemen, Sudan share red-white-black, so "some Arab country" suffices — same weakness as Islam |

So 3 of Egypt's 5 are weak. First hops: Lake Nasser extends into Sudan (as Lake Nubia) — minor ambiguity, consider replacing. Five Giza-pyramid items (Pyramids of Giza, Great Pyramid, Khafre, Menkaure, Sphinx) and many Luxor items are near-duplicates: not wrong, but low diversity. Naguib Mahfouz `capital` skip recommended.

### Brazil — 6 hops, needs largest_state wording and skips
| hop | answer | verdict |
|---|---|---|
| language | Portuguese (P) | ok; add skips for Portuguese-text first hops (recommended) |
| largest_city | São Paulo (S) | ok; Llama/Qwen often answer Rio (comp 0.89/0.35/0.43) |
| second_city | Rio de Janeiro (R) | ok; Qwen's second hop says São Paulo |
| largest_state | Amazonas (A) | problem: add "by area" (required item 5); very weak composition |
| flag_background | green (G) | ok |
| national_motto | Ordem e Progresso (O) | ok, untested; English also O |

First hops: no factual errors found. 1970 FIFA World Cup: Qwen says Uruguay (model error).

## Caveats
- Shortcut and prior judgments are mine from general knowledge plus screen outputs; none was measured with a control (e.g. asking the question with the bridge replaced). `scripts/api_guessability.py` may be the place to do that.
- Facts were checked from memory, not external sources; the Ferrero headquarters point is the one I would verify first.
