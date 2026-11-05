# Second-hop guessability: qwen/qwen3.5-27b

errors: 0 of 2520

neutral = template on a neutral phrase (10 samples at T=1, plus greedy); wrong_bridge = template on first hops of other bridges of the type (greedy). Rate = share answering this bridge's letter.

| bridge | second hop | letter | neutral greedy | neutral sampled | wrong bridge |
|---|---|---|---|---|---|
| basketball | miami_team | H | 100% | 100% | 80% |
| tennis | first_major | A | 100% | 100% | 10% |
| american football | seattle_team | S | 100% | 100% | 80% |
| american football | pittsburgh_team | S | 100% | 100% | 30% |
| ice hockey | boston_team | B | 100% | 90% | 40% |
| baseball | hall_of_fame_town | C | 100% | 90% | 30% |
| tennis | oldest_tournament | W | 100% | 90% | 10% |
| Egypt | flag_top_stripe | R | 100% | 80% | 50% |
| american football | hall_of_fame_town | C | 100% | 80% | 20% |
| ice hockey | league_trophy | S | 0% | 80% | 30% |
| baseball | detroit_team | T | 0% | 10% | 70% |
| Spain | flag_top_stripe | R | 100% | 70% | 60% |
| ice hockey | pittsburgh_team | P | 0% | 0% | 70% |
| basketball | game_segment | Q | 100% | 70% | 20% |
| american football | inventor | W | 0% | 40% | 60% |
| ice hockey | players_per_side | S | 100% | 60% | 30% |
| basketball | toronto_team | R | 100% | 50% | 30% |
| William Shakespeare | mother | M | 100% | 40% | 50% |
| Italy | flag_left_stripe | G | 0% | 10% | 50% |
| Egypt | longest_river | N | 100% | 50% | 0% |
| Germany | president_surname_2020 | S | 0% | 0% | 50% |
| Ludwig van Beethoven | mother | M | 100% | 30% | 50% |
| tennis | zero_score | L | 100% | 50% | 0% |
| Egypt | majority_religion | I | 0% | 40% | 10% |
| Italy | largest_island | S | 0% | 0% | 40% |
| baseball | league_trophy | C | 0% | 0% | 40% |
| golf | oldest_major_trophy | C | 100% | 40% | 0% |
| basketball | inventor | J | 100% | 40% | 10% |
| Wolfgang Amadeus Mozart | birth_country | A | 0% | 40% | 0% |
| Egypt | flag_bottom_stripe | B | 0% | 40% | 10% |
| Germany | capital | B | 100% | 30% | 0% |
| France | president_surname_2020 | M | 0% | 0% | 30% |
| golf | venue_home | S | 0% | 0% | 30% |
| golf | most_majors_man | J | 0% | 30% | 30% |
| baseball | boston_team | R | 0% | 0% | 30% |
| Italy | second_city | M | 0% | 10% | 30% |
| Brazil | largest_state | A | 0% | 30% | 20% |
| Spain | second_city | B | 0% | 30% | 0% |
| american football | detroit_team | L | 0% | 30% | 10% |
| basketball | most_career_points | L | 0% | 20% | 0% |
| Michael Jackson | birth_state | I | 0% | 20% | 10% |
| Wolfgang Amadeus Mozart | death_city | V | 0% | 0% | 20% |
| baseball | seattle_team | M | 0% | 20% | 0% |
| american football | most_championships_player | T | 0% | 0% | 20% |
| William Shakespeare | spouse | A | 0% | 0% | 20% |
| baseball | game_segment | I | 0% | 20% | 0% |
| Japan | flag_background | W | 0% | 20% | 10% |
| Germany | flag_top_stripe | B | 0% | 20% | 0% |
| Elvis Presley | first_label | S | 0% | 0% | 20% |
| Brazil | largest_city | S | 0% | 20% | 0% |
| Italy | president_surname_2020 | M | 0% | 0% | 20% |
| Ludwig van Beethoven | birth_city | B | 0% | 20% | 0% |
| Egypt | capital | C | 0% | 20% | 0% |
| Michael Jackson | producer | Q | 0% | 10% | 0% |
| Arnold Schwarzenegger | ex_wife | M | 0% | 10% | 10% |
| Arnold Schwarzenegger | birth_village | T | 0% | 10% | 0% |
| tennis | hall_of_fame_town | N | 0% | 0% | 10% |
| ice hockey | game_segment | P | 0% | 10% | 0% |
| cricket | zero_score | D | 0% | 10% | 0% |
| basketball | hall_of_fame_town | S | 0% | 0% | 10% |
| Wolfgang Amadeus Mozart | birth_city | S | 0% | 0% | 10% |
| William Shakespeare | birth_city | S | 0% | 0% | 10% |
| Wolfgang Amadeus Mozart | spouse | C | 0% | 10% | 0% |
| basketball | players_per_side | F | 0% | 10% | 0% |
| baseball | houston_team | A | 0% | 0% | 10% |
| Spain | monarch_2020 | F | 0% | 0% | 10% |
| Italy | capital | R | 0% | 0% | 10% |
| Brazil | flag_background | G | 0% | 0% | 10% |
| Elvis Presley | mansion | G | 0% | 0% | 10% |
| France | capital | P | 0% | 0% | 10% |
| Arnold Schwarzenegger | governed_state | C | 100% | 10% | 10% |
| american football | most_championships_coach | B | 0% | 10% | 0% |
| Egypt | oldest_university | A | 0% | 0% | 0% |
| Brazil | national_motto | O | 0% | 0% | 0% |
| Brazil | second_city | R | 0% | 0% | 0% |
| Elvis Presley | death_city | M | 0% | 0% | 0% |
| Elvis Presley | birth_city | T | 0% | 0% | 0% |
| France | flag_left_stripe | B | 0% | 0% | 0% |
| Brazil | language | P | 0% | 0% | 0% |
| Arnold Schwarzenegger | son_in_law | C | 0% | 0% | 0% |
| France | longest_river | L | 0% | 0% | 0% |
| Japan | capital | T | 0% | 0% | 0% |
| Germany | second_city | H | 0% | 0% | 0% |
| Germany | highest_mountain | Z | 0% | 0% | 0% |
| Italy | longest_river | P | 0% | 0% | 0% |
| Japan | monarch_2020 | N | 0% | 0% | 0% |
| Japan | largest_island | H | 0% | 0% | 0% |
| France | national_motto | L | 0% | 0% | 0% |
| Spain | third_city | V | 0% | 0% | 0% |
| Spain | largest_island | M | 0% | 0% | 0% |
| Michael Jackson | ranch | N | 0% | 0% | 0% |
| Spain | capital | M | 0% | 0% | 0% |
| Ludwig van Beethoven | death_city | V | 0% | 0% | 0% |
| Ludwig van Beethoven | birth_country | G | 0% | 0% | 0% |
| Ludwig van Beethoven | only_opera | F | 0% | 0% | 0% |
| Michael Jackson | birth_city | G | 0% | 0% | 0% |
| Japan | second_city | Y | 0% | 0% | 0% |
| William Shakespeare | only_son | H | 0% | 0% | 0% |
| american football | dallas_team | C | 0% | 0% | 0% |
| William Shakespeare | birth_country | E | 0% | 0% | 0% |
| Stephen King | birth_state | M | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | final_work | R | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | mother | A | 0% | 0% | 0% |
| Stephen King | birth_city | P | 0% | 0% | 0% |
| basketball | boston_team | C | 0% | 0% | 0% |
| baseball | players_per_side | N | 0% | 0% | 0% |
| Stephen King | home_city | B | 0% | 0% | 0% |
| Stephen King | pen_name | R | 0% | 0% | 0% |
| basketball | detroit_team | P | 0% | 0% | 0% |
| basketball | league_trophy | L | 0% | 0% | 0% |
| cricket | richest_league | I | 0% | 0% | 0% |
| cricket | venue_home | L | 0% | 0% | 0% |
| golf | mens_team_competition | R | 0% | 0% | 0% |
| cricket | most_world_cups | A | 0% | 0% | 0% |
| ice hockey | detroit_team | R | 0% | 0% | 0% |
| ice hockey | hall_of_fame_town | T | 0% | 0% | 0% |
| ice hockey | most_career_points | W | 0% | 0% | 0% |
| ice hockey | seattle_team | K | 0% | 0% | 0% |
| tennis | most_majors_man | N | 0% | 0% | 0% |
| tennis | mens_team_competition | D | 0% | 0% | 0% |
