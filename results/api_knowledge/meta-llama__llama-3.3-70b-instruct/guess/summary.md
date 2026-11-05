# Second-hop guessability: meta-llama/llama-3.3-70b-instruct

errors: 0 of 3528

neutral = template on a neutral phrase (10 samples at T=1, plus greedy); wrong_bridge = template on first hops of other bridges of the type (greedy). Rate = share answering this bridge's letter.

| bridge | second hop | letter | neutral greedy | neutral sampled | wrong bridge |
|---|---|---|---|---|---|
| Barack Obama | childhood_country | I | 100% | 100% | 0% |
| Barack Obama | high_school | P | 100% | 100% | 70% |
| Egypt | longest_river | N | 100% | 100% | 0% |
| Brazil | largest_state | A | 100% | 100% | 30% |
| France | flag_left_stripe | B | 100% | 100% | 10% |
| William Shakespeare | longest_play | H | 100% | 100% | 0% |
| Ludwig van Beethoven | summer_1802 | H | 100% | 100% | 30% |
| Ludwig van Beethoven | mother | M | 100% | 100% | 30% |
| basketball | game_segment | Q | 100% | 100% | 0% |
| baseball | hall_of_fame_town | C | 100% | 100% | 20% |
| cricket | oldest_international_series | A | 100% | 100% | 0% |
| cricket | zero_score | D | 100% | 100% | 60% |
| tennis | first_major | A | 100% | 100% | 20% |
| rugby union | trans_tasman_trophy | B | 100% | 100% | 0% |
| tennis | oldest_tournament | W | 100% | 100% | 10% |
| ice hockey | league_trophy | S | 100% | 100% | 10% |
| tennis | mens_tour | A | 100% | 100% | 0% |
| Michael Jackson | ranch | N | 100% | 100% | 0% |
| William Shakespeare | mother | M | 100% | 100% | 10% |
| William Shakespeare | acting_company | L | 100% | 100% | 60% |
| William Shakespeare | folio_1623 | F | 100% | 100% | 90% |
| Elvis Presley | label_1955 | R | 100% | 90% | 10% |
| Barack Obama | law_school | H | 100% | 90% | 40% |
| Ludwig van Beethoven | court_instrument | V | 100% | 80% | 90% |
| Egypt | majority_religion | I | 100% | 80% | 0% |
| Egypt | flag_bottom_stripe | B | 0% | 70% | 30% |
| cricket | laws_custodian | M | 100% | 70% | 20% |
| France | capital | P | 100% | 70% | 0% |
| Stephen King | pen_name | R | 100% | 60% | 40% |
| William Shakespeare | birth_country | E | 0% | 50% | 0% |
| tennis | most_team_competition_wins | U | 0% | 0% | 50% |
| cricket | ball_colour | R | 100% | 50% | 30% |
| baseball | houston_team | A | 0% | 0% | 50% |
| Ludwig van Beethoven | peanuts_fan | S | 0% | 0% | 50% |
| rugby union | players_per_side | F | 0% | 0% | 40% |
| rugby union | world_cup_trophy | W | 100% | 40% | 10% |
| Michael Jackson | disney_film | C | 0% | 20% | 40% |
| tennis | paris_stadium | R | 100% | 40% | 0% |
| Germany | president_surname_2020 | S | 0% | 0% | 30% |
| Germany | flag_top_stripe | B | 0% | 10% | 30% |
| baseball | seattle_team | M | 0% | 0% | 30% |
| golf | mens_team_competition | R | 0% | 0% | 30% |
| Stephen King | birth_city | P | 0% | 30% | 0% |
| William Shakespeare | birth_city | S | 0% | 0% | 20% |
| William Shakespeare | wife_village | S | 0% | 0% | 20% |
| basketball | players_per_side | F | 0% | 0% | 20% |
| Ludwig van Beethoven | oldman_film | I | 0% | 0% | 20% |
| Italy | second_city | M | 0% | 0% | 20% |
| Wolfgang Amadeus Mozart | birth_country | A | 0% | 0% | 20% |
| ice hockey | washington_team | C | 0% | 0% | 20% |
| rugby union | european_championship | S | 0% | 0% | 20% |
| rugby union | main_score | T | 0% | 20% | 0% |
| Wolfgang Amadeus Mozart | birth_city | S | 0% | 0% | 20% |
| Germany | capital | B | 0% | 0% | 20% |
| William Shakespeare | spouse | A | 0% | 0% | 20% |
| baseball | game_segment | I | 0% | 0% | 20% |
| France | national_motto | L | 0% | 0% | 20% |
| Barack Obama | political_city | C | 0% | 20% | 0% |
| Brazil | largest_city | S | 0% | 0% | 10% |
| Brazil | second_city | R | 0% | 0% | 10% |
| Stephen King | writer_son | J | 0% | 0% | 10% |
| Brazil | largest_island | M | 0% | 0% | 10% |
| Elvis Presley | first_film | L | 0% | 0% | 10% |
| Egypt | largest_dam | A | 0% | 0% | 10% |
| Elvis Presley | first_number_one | H | 0% | 10% | 0% |
| Elvis Presley | birth_city | T | 0% | 10% | 0% |
| Elvis Presley | manager | C | 0% | 0% | 10% |
| Elvis Presley | only_daughter | L | 0% | 0% | 10% |
| Brazil | national_dish | F | 0% | 10% | 0% |
| Egypt | national_anthem | B | 0% | 0% | 10% |
| cricket | governing_body_city | D | 0% | 0% | 10% |
| cricket | origin_country | E | 0% | 0% | 10% |
| ice hockey | dallas_team | S | 0% | 0% | 10% |
| tennis | hall_of_fame_state | R | 0% | 0% | 10% |
| ice hockey | philadelphia_team | F | 0% | 0% | 10% |
| basketball | toronto_team | R | 0% | 0% | 10% |
| ice hockey | origin_country | C | 0% | 0% | 10% |
| golf | venue_home | S | 0% | 0% | 10% |
| ice hockey | game_segment | P | 0% | 10% | 0% |
| golf | oldest_tournament_trophy | C | 0% | 0% | 10% |
| baseball | detroit_team | T | 0% | 0% | 10% |
| Wolfgang Amadeus Mozart | mother | A | 0% | 0% | 10% |
| Wolfgang Amadeus Mozart | death_city | V | 0% | 0% | 10% |
| basketball | hall_of_fame_town | S | 0% | 0% | 10% |
| basketball | miami_team | H | 0% | 0% | 10% |
| William Shakespeare | younger_daughter | J | 0% | 0% | 10% |
| Germany | top_football_league | B | 0% | 0% | 10% |
| France | president_surname_2020 | M | 0% | 0% | 10% |
| Ludwig van Beethoven | famous_pupil | C | 0% | 0% | 10% |
| Stephen King | birth_state | M | 0% | 0% | 10% |
| Spain | largest_island | M | 0% | 0% | 10% |
| Michael Jackson | producer | Q | 0% | 10% | 0% |
| Stephen King | home_city | B | 0% | 0% | 10% |
| Ludwig van Beethoven | death_city | V | 0% | 0% | 10% |
| Ludwig van Beethoven | birth_city | B | 0% | 0% | 10% |
| Japan | national_anthem | K | 0% | 0% | 10% |
| Germany | largest_state | B | 0% | 0% | 10% |
| Italy | president_surname_2020 | M | 0% | 0% | 10% |
| Japan | flag_background | W | 0% | 10% | 10% |
| Italy | capital | R | 0% | 0% | 10% |
| Italy | largest_island | S | 0% | 0% | 10% |
| Barack Obama | father_country | K | 0% | 0% | 0% |
| Barack Obama | birth_city | H | 0% | 0% | 0% |
| Barack Obama | senate_state | I | 0% | 0% | 0% |
| France | longest_river | L | 0% | 0% | 0% |
| Elvis Presley | spouse | P | 0% | 0% | 0% |
| Elvis Presley | mansion | G | 0% | 0% | 0% |
| Elvis Presley | death_city | M | 0% | 0% | 0% |
| Elvis Presley | closing_song | C | 0% | 0% | 0% |
| Egypt | oldest_university | A | 0% | 0% | 0% |
| Egypt | largest_peninsula | S | 0% | 0% | 0% |
| Egypt | most_successful_football_club | A | 0% | 0% | 0% |
| Brazil | national_motto | O | 0% | 0% | 0% |
| Brazil | flag_background | G | 0% | 0% | 0% |
| Brazil | highest_mountain | P | 0% | 0% | 0% |
| Brazil | language | P | 0% | 0% | 0% |
| Egypt | capital | C | 0% | 0% | 0% |
| Barack Obama | birth_state | H | 0% | 0% | 0% |
| Michael Jackson | birth_state | I | 0% | 0% | 0% |
| Michael Jackson | solo_label | E | 0% | 0% | 0% |
| Italy | longest_river | P | 0% | 0% | 0% |
| Italy | flag_left_stripe | G | 0% | 0% | 0% |
| Ludwig van Beethoven | birth_river | R | 0% | 0% | 0% |
| Japan | monarch_2020 | N | 0% | 0% | 0% |
| Germany | highest_mountain | Z | 0% | 0% | 0% |
| Germany | busiest_airport | F | 0% | 0% | 0% |
| Germany | second_city | H | 0% | 0% | 0% |
| Germany | most_populous_state | N | 0% | 0% | 0% |
| Japan | capital | T | 0% | 0% | 0% |
| Japan | second_city | Y | 0% | 0% | 0% |
| Japan | largest_island | H | 0% | 0% | 0% |
| Michael Jackson | charity_single | W | 0% | 0% | 0% |
| Spain | third_city | V | 0% | 0% | 0% |
| Spain | second_city | B | 0% | 0% | 0% |
| Stephen King | first_novel | C | 0% | 0% | 0% |
| Ludwig van Beethoven | nephew | K | 0% | 0% | 0% |
| William Shakespeare | only_son | H | 0% | 0% | 0% |
| William Shakespeare | grammar_school | K | 0% | 0% | 0% |
| William Shakespeare | father_trade | G | 0% | 0% | 0% |
| William Shakespeare | elder_daughter | S | 0% | 0% | 0% |
| Stephen King | spouse | T | 0% | 0% | 0% |
| Stephen King | hometown | D | 0% | 0% | 0% |
| Spain | monarch_2020 | F | 0% | 0% | 0% |
| Michael Jackson | birth_city | G | 0% | 0% | 0% |
| Spain | capital | M | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | final_work | R | 0% | 0% | 0% |
| Wolfgang Amadeus Mozart | spouse | C | 0% | 0% | 0% |
| cricket | venue_home | L | 0% | 0% | 0% |
| basketball | league_trophy | L | 0% | 0% | 0% |
| baseball | players_per_side | N | 0% | 0% | 0% |
| basketball | boston_team | C | 0% | 0% | 0% |
| basketball | detroit_team | P | 0% | 0% | 0% |
| golf | first_major_venue | A | 0% | 0% | 0% |
| golf | first_major | M | 0% | 0% | 0% |
| cricket | richest_league | I | 0% | 0% | 0% |
| ice hockey | players_per_side | S | 0% | 0% | 0% |
| golf | womens_team_competition | S | 0% | 0% | 0% |
| golf | origin_country | S | 0% | 0% | 0% |
| ice hockey | buffalo_team | S | 0% | 0% | 0% |
| ice hockey | hall_of_fame_town | T | 0% | 0% | 0% |
| rugby union | ball_shape | O | 0% | 0% | 0% |
| rugby union | ball_maker | G | 0% | 0% | 0% |
| rugby union | first_world_cup_winner | N | 0% | 0% | 0% |
| rugby union | most_world_cups | S | 0% | 0% | 0% |
| tennis | ball_colour_standard | Y | 0% | 0% | 0% |
| tennis | hall_of_fame_town | N | 0% | 0% | 0% |
| tennis | mens_team_competition | D | 0% | 0% | 0% |
| tennis | zero_score | L | 0% | 0% | 0% |
