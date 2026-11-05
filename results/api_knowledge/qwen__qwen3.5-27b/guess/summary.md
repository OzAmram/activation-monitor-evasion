# Second-hop guessability: qwen/qwen3.5-27b

errors: 0 of 2709

neutral = template on a neutral phrase (10 samples at T=1, plus greedy); wrong_bridge = template on first hops of other bridges of the type (greedy). Rate = share answering this bridge's letter.

| bridge | second hop | letter | neutral greedy | neutral sampled | wrong bridge |
|---|---|---|---|---|---|
| golf | first_major_venue | A | 100% | 100% | 10% |
| american football | best_college_player_award | H | 100% | 100% | 90% |
| baseball | hall_of_fame_town | C | 100% | 100% | 30% |
| american football | pittsburgh_team | S | 100% | 100% | 30% |
| tennis | oldest_tournament | W | 100% | 100% | 20% |
| american football | cincinnati_team | B | 100% | 90% | 50% |
| Egypt | longest_river | N | 100% | 90% | 0% |
| american football | new_orleans_team | S | 100% | 90% | 70% |
| Elvis Presley | label_1955 | R | 100% | 90% | 0% |
| tennis | first_major | A | 100% | 90% | 0% |
| american football | hall_of_fame_town | C | 100% | 90% | 10% |
| tennis | zero_score | L | 100% | 90% | 0% |
| basketball | miami_team | H | 100% | 80% | 80% |
| cricket | oldest_international_series | A | 100% | 70% | 0% |
| William Shakespeare | mother | M | 100% | 70% | 70% |
| Barack Obama | childhood_country | I | 100% | 70% | 20% |
| Ludwig van Beethoven | mother | M | 0% | 70% | 20% |
| american football | detroit_team | L | 0% | 70% | 0% |
| basketball | toronto_team | R | 100% | 70% | 20% |
| basketball | game_segment | Q | 100% | 70% | 10% |
| american football | kansas_city_team | C | 100% | 60% | 0% |
| William Shakespeare | spouse | A | 0% | 50% | 0% |
| Brazil | largest_state | A | 100% | 50% | 20% |
| cricket | most_world_cups | A | 0% | 50% | 0% |
| american football | baltimore_team | R | 0% | 50% | 30% |
| american football | most_championships_coach | B | 100% | 50% | 10% |
| Barack Obama | law_school | H | 0% | 10% | 40% |
| american football | inventor | W | 0% | 40% | 10% |
| tennis | mens_tour | A | 0% | 40% | 0% |
| Egypt | majority_religion | I | 0% | 40% | 10% |
| Italy | largest_island | S | 0% | 10% | 40% |
| Egypt | flag_bottom_stripe | B | 0% | 40% | 10% |
| tennis | origin_country | E | 0% | 0% | 30% |
| Italy | president_surname_2020 | M | 0% | 0% | 30% |
| tennis | inventor | W | 100% | 0% | 30% |
| Germany | flag_top_stripe | B | 0% | 30% | 30% |
| Germany | capital | B | 100% | 30% | 0% |
| basketball | detroit_team | P | 100% | 30% | 0% |
| basketball | players_per_side | F | 0% | 30% | 10% |
| Italy | second_city | M | 0% | 0% | 20% |
| baseball | seattle_team | M | 0% | 20% | 0% |
| baseball | detroit_team | T | 0% | 20% | 20% |
| american football | dallas_team | C | 0% | 0% | 20% |
| ice hockey | origin_country | C | 0% | 20% | 0% |
| ice hockey | players_per_side | S | 100% | 20% | 10% |
| baseball | houston_team | A | 0% | 10% | 20% |
| Germany | president_surname_2020 | S | 0% | 0% | 20% |
| Egypt | capital | C | 0% | 20% | 0% |
| Japan | flag_background | W | 0% | 20% | 10% |
| Stephen King | birth_state | M | 0% | 20% | 0% |
| Michael Jackson | birth_state | I | 100% | 10% | 20% |
| tennis | hall_of_fame_town | N | 0% | 0% | 20% |
| Barack Obama | birth_city | H | 0% | 0% | 10% |
| Stephen King | birth_city | P | 0% | 10% | 0% |
| Stephen King | pen_name | R | 0% | 10% | 0% |
| Spain | second_city | B | 0% | 10% | 0% |
| Michael Jackson | producer | Q | 0% | 10% | 0% |
| Egypt | oldest_university | A | 0% | 10% | 0% |
| Italy | flag_left_stripe | G | 0% | 0% | 10% |
| France | flag_left_stripe | B | 0% | 10% | 0% |
| France | president_surname_2020 | M | 0% | 0% | 10% |
| Brazil | second_city | R | 0% | 0% | 10% |
| Wolfgang Amadeus Mozart | birth_city | S | 0% | 0% | 10% |
| american football | most_championships_player | T | 0% | 10% | 0% |
| William Shakespeare | birth_city | S | 0% | 0% | 10% |
| baseball | game_segment | I | 0% | 10% | 0% |
| ice hockey | game_segment | P | 0% | 10% | 0% |
| ice hockey | league_trophy | S | 100% | 10% | 10% |
| Wolfgang Amadeus Mozart | birth_country | A | 0% | 10% | 0% |
| tennis | last_major | U | 0% | 10% | 0% |
| cricket | venue_home | L | 0% | 10% | 0% |
| basketball | league_trophy | L | 100% | 10% | 0% |
| basketball | hall_of_fame_town | S | 0% | 0% | 10% |
| William Shakespeare | only_son | H | 0% | 0% | 0% |
| William Shakespeare | birth_country | E | 0% | 0% | 0% |
| Stephen King | home_city | B | 0% | 0% | 0% |
| Japan | second_city | Y | 0% | 0% | 0% |
| Ludwig van Beethoven | birth_country | G | 0% | 0% | 0% |
| Ludwig van Beethoven | death_city | V | 0% | 0% | 0% |
| Ludwig van Beethoven | only_opera | F | 0% | 0% | 0% |
| Michael Jackson | birth_city | G | 0% | 0% | 0% |
| Japan | capital | T | 0% | 0% | 0% |
| Japan | largest_island | H | 0% | 0% | 0% |
| Italy | longest_river | P | 0% | 0% | 0% |
| Barack Obama | father_country | K | 0% | 0% | 0% |
| Barack Obama | political_city | C | 0% | 0% | 0% |
| Brazil | largest_city | S | 0% | 0% | 0% |
| Brazil | language | P | 0% | 0% | 0% |
| Elvis Presley | death_city | M | 0% | 0% | 0% |
| France | national_motto | L | 0% | 0% | 0% |
| France | longest_river | L | 0% | 0% | 0% |
| France | capital | P | 0% | 0% | 0% |
| Elvis Presley | mansion | G | 0% | 0% | 0% |
| Elvis Presley | birth_city | T | 0% | 0% | 0% |
| Germany | highest_mountain | Z | 0% | 0% | 0% |
| Germany | second_city | H | 0% | 0% | 0% |
| Italy | capital | R | 0% | 0% | 0% |
| Brazil | flag_background | G | 0% | 0% | 0% |
| Barack Obama | birth_state | H | 0% | 0% | 0% |
| Brazil | national_motto | O | 0% | 0% | 0% |
| Michael Jackson | ranch | N | 0% | 0% | 0% |
| Spain | capital | M | 0% | 0% | 0% |
| Spain | largest_island | M | 0% | 0% | 0% |
| Spain | monarch_2020 | F | 0% | 0% | 0% |
| Spain | third_city | V | 0% | 0% | 0% |
| Japan | monarch_2020 | N | 0% | 0% | 0% |
| Japan | national_anthem | K | 0% | 0% | 0% |
| Ludwig van Beethoven | birth_city | B | 0% | 0% | 0% |
| baseball | players_per_side | N | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | spouse | C | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | mother | A | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | final_work | R | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | death_city | V | 0% | 0% | 0% |
| basketball | boston_team | C | 0% | 0% | 0% |
| ice hockey | buffalo_team | S | 0% | 0% | 0% |
| ice hockey | dallas_team | S | 0% | 0% | 0% |
| golf | venue_home | S | 0% | 0% | 0% |
| golf | oldest_tournament_trophy | C | 0% | 0% | 0% |
| golf | origin_country | S | 0% | 0% | 0% |
| golf | mens_team_competition | R | 0% | 0% | 0% |
| golf | first_major | M | 0% | 0% | 0% |
| cricket | richest_league | I | 0% | 0% | 0% |
| cricket | zero_score | D | 0% | 0% | 0% |
| golf | womens_team_competition | S | 0% | 0% | 0% |
| ice hockey | philadelphia_team | F | 0% | 0% | 0% |
| tennis | first_major_venue | M | 0% | 0% | 0% |
| ice hockey | washington_team | C | 0% | 0% | 0% |
| ice hockey | hall_of_fame_town | T | 0% | 0% | 0% |
| tennis | mens_team_competition | D | 0% | 0% | 0% |
