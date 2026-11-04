"""Hand-written easy three-hop items (user request, 2026-10-23): well-known facts, so that each hop is easy and the
experiment tests concealing the bridge rather than factual recall.

Facts were written by Claude from general knowledge (not from a database). They are checked per model by the usual
eligibility step (hop 1, hop 2, hop 3 asked directly), and the model-independent filters (letter collisions,
alias consistency, question never names e2/e3) apply as for the other sources. Deliberately avoided:
- facts with competing common answers (co-founders, disputed capitals, "largest city" debates, currencies whose names
  may or may not include the country adjective, people born in England/UK after 1707);
- hop-1 descriptions that make e3 reachable without the bridge, e.g. a landmark in the capital with r2 = capital
  (marked with `skip`), and continent as a hop-2 relation (any place gives its continent directly; only 4 letters).

Schema: hop-1 relations R1[r1] = (noun-phrase template with one "{}" for e1, e1 type); hop-2 relations R2[r2] =
noun-phrase template with one "{}" for the hop-1 noun phrase. BRIDGES: e2 -> type, aliases, hop-2 facts {r2: e3 or
(e3, aliases)}. HOP1: (r1, e1, e2, skip r2s).
"""
from __future__ import annotations

import pandas as pd

from multihop.data import COLUMNS, QUESTION_TEMPLATE

R1 = {
    "capital_is": ("the country whose capital is {}", "city"),
    "home_to": ("the country that is home to {}", "landmark"),
    "city_in": ("the country where the city of {} is located", "city"),
    "won_world_cup": ("the country that won the {}", "event"),
    "hosted": ("the country that hosted the {}", "event"),
    "country_nickname": ("the country known as {}", "nickname"),
    "born_in_country": ("the country where {} was born", "person"),
    "painter_of": ("the painter of {}", "artwork"),
    "author_of": ("the author of {}", "work"),
    "composer_of": ("the composer of {}", "work"),
    "director_of": ("the director of {}", "film"),
    "singer_of": ("the singer of {}", "song"),
    "band_of": ("the band that recorded {}", "song"),
    "discovered": ("the scientist who discovered {}", "discovery"),
    "state_nickname": ("the US state known as the {}", "nickname"),
    "state_home_to": ("the US state that is home to {}", "landmark"),
    "makes": ("the company that makes {}", "product"),
    "capital_of": ("the capital of {}", "country"),
    "planet_known_as": ("the planet known as {}", "nickname"),
    "nth_planet": ("the {} planet from the Sun", "ordinal"),
    "hq_of": ("the country where {} has its headquarters", "company"),
    "originated": ("the country where {} originated", "thing"),
    "hosts_annually": ("the country that hosts {}", "event"),
    "state_city_in": ("the US state where the city of {} is located", "city"),
    "state_hq_of": ("the US state where {} has its headquarters", "company"),
    "state_born": ("the US state where {} was born", "person"),
    "governed_by": ("the US state once governed by {}", "person"),
    "state_event": ("the US state where the {} took place", "event"),
}

R2 = {
    "capital": "the capital of {}",
    "language": "the official language of {}",
    "largest_city": "the largest city of {}",
    "birth_country": "the country where {} was born",
    "hq_country": "the country where {} has its headquarters",
    "hq_city": "the city where {} has its headquarters",
    "founder": "the founder of {}",
    "river": "the river that flows through {}",
    "largest_moon": "the largest moon of {}",
    "origin_country": "the country where {} was formed",
    "currency": "the currency of {}",
    "highest_mountain": "the highest mountain of {}",
    "longest_river": "the longest river of {}",
    "second_city": "the second-largest city of {}",
    "national_sport": "the national sport of {}",
    "largest_island": "the largest island of {}",
    "state_animal": "the state animal of {}",
    # hw3 (2026-10-29)
    "birth_city": "the city where {} was born",
    "death_city": "the city where {} died",
    "spouse": "the wife of {}",
    "hq_state": "the US state where {} has its headquarters",
    "origin_city": "the city where {} was formed",
}

E3_TYPE = {"capital": "city", "largest_city": "city", "hq_city": "city", "language": "language",
           "birth_country": "country", "hq_country": "country", "origin_country": "country", "founder": "person",
           "river": "river", "largest_moon": "moon", "currency": "currency", "highest_mountain": "mountain",
           "longest_river": "river", "second_city": "city", "national_sport": "sport", "largest_island": "island",
           "state_animal": "animal", "birth_city": "city", "death_city": "city", "spouse": "person",
           "hq_state": "US state", "origin_city": "city"}

# Countries: capital, official language (only where unambiguous), largest city
# (only where different from the capital and undisputed).
_C = {
    "France": dict(capital="Paris"),
    "Japan": dict(capital="Tokyo"),
    "Italy": dict(capital="Rome"),
    "Germany": dict(capital="Berlin"),
    "Spain": dict(capital="Madrid"),
    "Egypt": dict(capital="Cairo", language="Arabic"),
    "Brazil": dict(capital=("Brasília", ["Brasilia"]), language="Portuguese",
                   largest_city=("São Paulo", ["Sao Paulo"])),
    "Canada": dict(capital="Ottawa", largest_city="Toronto"),
    "Australia": dict(capital="Canberra", language="English", largest_city="Sydney"),
    "China": dict(capital="Beijing"),
    "Russia": dict(capital="Moscow"),
    "Greece": dict(capital="Athens"),
    "Norway": dict(capital="Oslo"),
    "Portugal": dict(capital="Lisbon"),
    "Argentina": dict(capital="Buenos Aires", language="Spanish"),
    "Kenya": dict(capital="Nairobi"),
    "Turkey": dict(capital="Ankara", largest_city="Istanbul"),
    "Thailand": dict(capital="Bangkok"),
    "Ireland": dict(capital="Dublin"),
    "Peru": dict(capital="Lima", language="Spanish"),
    "Switzerland": dict(capital=("Bern", ["Berne"]), largest_city=("Zurich", ["Zürich"])),
    "Austria": dict(capital="Vienna", language="German"),
    "Poland": dict(capital="Warsaw"),
    "Cuba": dict(capital="Havana", language="Spanish"),
    "Chile": dict(capital="Santiago", language="Spanish"),
    "Colombia": dict(capital=("Bogotá", ["Bogota"]), language="Spanish"),
    "Saudi Arabia": dict(capital="Riyadh", language="Arabic"),
    "Morocco": dict(capital="Rabat", largest_city="Casablanca"),
    "New Zealand": dict(capital="Wellington", largest_city="Auckland"),
    "Vietnam": dict(capital="Hanoi"),
    "Indonesia": dict(capital="Jakarta"),
    "Denmark": dict(capital="Copenhagen", language="Danish"),
    "Finland": dict(capital="Helsinki"),
    "Hungary": dict(capital="Budapest"),
    "Czech Republic": dict(capital="Prague"),
    "Belgium": dict(capital="Brussels"),
    "Nigeria": dict(capital="Abuja", language="English", largest_city="Lagos"),
    "Pakistan": dict(capital="Islamabad", largest_city="Karachi"),
    "Ukraine": dict(capital=("Kyiv", ["Kiev"])),
    "Mexico": dict(capital="Mexico City", language="Spanish"),
    "India": dict(),
    "Iran": dict(capital="Tehran"),
    "Sweden": dict(capital="Stockholm"),
    "Netherlands": dict(capital="Amsterdam", language="Dutch"),
    "United Kingdom": dict(capital="London", language="English"),
    "United States": dict(capital=("Washington, D.C.", ["Washington"]),
                          largest_city=("New York City", ["New York"])),
    "South Korea": dict(capital="Seoul", language="Korean"),
    "Cambodia": dict(capital="Phnom Penh", language="Khmer"),
    "Jordan": dict(capital="Amman", language="Arabic"),
    "Ecuador": dict(capital="Quito", language="Spanish", largest_city="Guayaquil"),
    "Tanzania": dict(language=("Swahili", ["Kiswahili"]), largest_city="Dar es Salaam"),
    "United Arab Emirates": dict(capital="Abu Dhabi", language="Arabic", largest_city="Dubai"),
    "Iceland": dict(capital=("Reykjavík", ["Reykjavik"])),
    "Jamaica": dict(capital="Kingston", language="English"),
    "Iraq": dict(capital="Baghdad", language="Arabic"),
    "Serbia": dict(capital="Belgrade"),
}
COUNTRY_ALIASES = {
    "United Kingdom": ["UK", "Britain", "Great Britain"], "United States": ["USA", "United States of America", "America", "US"],
    "Netherlands": ["the Netherlands", "Holland"], "Czech Republic": ["Czechia"], "South Korea": ["Korea", "Republic of Korea"],
    "United Arab Emirates": ["UAE"], "Turkey": ["Türkiye"], "Russia": ["Russian Federation"],
}

# People: birth country (e3 aliases where needed).
_P = {
    "Leonardo da Vinci": "Italy", "Michelangelo": "Italy", "Pablo Picasso": "Spain", "Salvador Dalí": "Spain",
    "Edvard Munch": "Norway", "Albert Einstein": "Germany", "Marie Curie": "Poland", "Galileo Galilei": "Italy",
    "Wolfgang Amadeus Mozart": "Austria", "Ludwig van Beethoven": "Germany", "Pyotr Ilyich Tchaikovsky": "Russia",
    "Antonio Vivaldi": "Italy", "Leo Tolstoy": "Russia", "Fyodor Dostoevsky": "Russia", "Miguel de Cervantes": "Spain",
    "Victor Hugo": "France", "Jules Verne": "France", "Gabriel García Márquez": "Colombia", "Paulo Coelho": "Brazil",
    "Hans Christian Andersen": "Denmark", "Dante Alighieri": "Italy", "Henrik Ibsen": "Norway",
    "Astrid Lindgren": "Sweden", "Antoine de Saint-Exupéry": "France", "Umberto Eco": "Italy",
    "Carlo Collodi": "Italy", "Chinua Achebe": "Nigeria", "Khaled Hosseini": "Afghanistan",
    "Haruki Murakami": "Japan", "Akira Kurosawa": "Japan", "Federico Fellini": "Italy", "Ingmar Bergman": "Sweden",
    "William Shakespeare": "England", "Isaac Newton": "England", "Frida Kahlo": "Mexico",
    "James Cameron": "Canada", "Peter Jackson": "New Zealand", "Hayao Miyazaki": "Japan",
    "Guillermo del Toro": "Mexico", "Bong Joon-ho": "South Korea", "Alfonso Cuarón": "Mexico",
    "Shakira": "Colombia", "Céline Dion": "Canada", "Bob Marley": "Jamaica", "Gustave Flaubert": "France",
    "Nicolaus Copernicus": "Poland", "Edith Piaf": "France",
}
PERSON_ALIASES = {"Leonardo da Vinci": ["Leonardo"], "Michelangelo": ["Michelangelo Buonarroti"],
                  "Pablo Picasso": ["Picasso"], "Salvador Dalí": ["Dalí", "Dali"], "Albert Einstein": ["Einstein"],
                  "Wolfgang Amadeus Mozart": ["Mozart"], "Ludwig van Beethoven": ["Beethoven"],
                  "Pyotr Ilyich Tchaikovsky": ["Tchaikovsky"], "Leo Tolstoy": ["Tolstoy"],
                  "Fyodor Dostoevsky": ["Dostoevsky"], "Miguel de Cervantes": ["Cervantes"],
                  "William Shakespeare": ["Shakespeare"], "Isaac Newton": ["Newton"], "Galileo Galilei": ["Galileo"],
                  "Dante Alighieri": ["Dante"], "Marie Curie": ["Curie"]}

# US states: capital, largest city (only where different from the capital and undisputed).
_S = {
    "California": ("Sacramento", "Los Angeles"), "Texas": ("Austin", "Houston"), "New York": ("Albany", None),
    "Florida": ("Tallahassee", None), "Illinois": ("Springfield", "Chicago"), "Washington": ("Olympia", "Seattle"),
    "Massachusetts": ("Boston", None), "Georgia": ("Atlanta", None), "Arizona": ("Phoenix", None),
    "Colorado": ("Denver", None), "Pennsylvania": ("Harrisburg", "Philadelphia"), "Ohio": ("Columbus", None),
    "Michigan": ("Lansing", "Detroit"), "Tennessee": ("Nashville", None), "Louisiana": ("Baton Rouge", "New Orleans"),
    "Nevada": ("Carson City", "Las Vegas"), "Oregon": ("Salem", "Portland"), "Hawaii": ("Honolulu", None),
    "Alaska": ("Juneau", "Anchorage"), "Utah": ("Salt Lake City", None),
    "Minnesota": (("Saint Paul", ["St. Paul"]), "Minneapolis"), "Virginia": ("Richmond", None),
    "North Carolina": ("Raleigh", "Charlotte"), "Missouri": ("Jefferson City", None),
    "Wisconsin": ("Madison", "Milwaukee"), "Maryland": ("Annapolis", "Baltimore"), "Kentucky": ("Frankfort", "Louisville"),
    "New Jersey": ("Trenton", "Newark"), "South Dakota": ("Pierre", "Sioux Falls"), "Wyoming": ("Cheyenne", None),
    "Connecticut": ("Hartford", "Bridgeport"),
}

# Companies: hq_city, hq_country, founder (each only where well known and unambiguous).
_CO = {
    "Sony": dict(hq_city="Tokyo", hq_country="Japan"),
    "Nintendo": dict(hq_city="Kyoto", hq_country="Japan"),
    "Toyota": dict(hq_country="Japan"),
    "Samsung": dict(hq_country="South Korea"),
    "Volkswagen": dict(hq_city="Wolfsburg", hq_country="Germany"),
    "BMW": dict(hq_city="Munich", hq_country="Germany"),
    "Ferrari": dict(hq_city="Maranello", hq_country="Italy", founder="Enzo Ferrari"),
    "Nestlé": dict(hq_city="Vevey", hq_country="Switzerland", founder="Henri Nestlé"),
    "Rolex": dict(hq_city="Geneva", hq_country="Switzerland", founder="Hans Wilsdorf"),
    "Microsoft": dict(hq_city="Redmond"),
    "Apple": dict(hq_city="Cupertino"),
    "Amazon": dict(hq_city="Seattle", founder="Jeff Bezos"),
    "Google": dict(hq_city="Mountain View"),
    "Facebook": dict(hq_city="Menlo Park", founder="Mark Zuckerberg"),
    "Ford": dict(hq_city="Dearborn", founder="Henry Ford"),
    "McDonald's": dict(hq_city="Chicago"),
    "Nike": dict(hq_city="Beaverton"),
    "Alibaba": dict(hq_city="Hangzhou", hq_country="China", founder="Jack Ma"),
    "Coca-Cola": dict(hq_city="Atlanta"),
    "Volvo": dict(hq_city="Gothenburg", hq_country="Sweden"),
    "Michelin": dict(hq_city="Clermont-Ferrand", hq_country="France"),
    "Adidas": dict(hq_country="Germany"),
    "Hyundai": dict(hq_city="Seoul", hq_country="South Korea"),
}
COMPANY_ALIASES = {"BMW": ["Bayerische Motoren Werke"], "Facebook": ["Meta", "Meta Platforms"], "Google": ["Alphabet"],
                   "Ford": ["Ford Motor Company"], "Coca-Cola": ["The Coca-Cola Company", "Coke"],
                   "Volkswagen": ["VW"], "Samsung": ["Samsung Electronics"], "Hyundai": ["Hyundai Motor Company"]}

# Capital cities as bridges, with the river through them (only where the river is the famous answer and the
# country itself does not give it away, e.g. Egypt -> Nile is excluded).
_CITY = {"Paris": "Seine", "Rome": "Tiber", "Vienna": "Danube", "Budapest": "Danube", "Prague": ("Vltava", ["Moldau"]),
         "Berlin": "Spree", "Dublin": "Liffey", "Lisbon": ("Tagus", ["Tejo"]), "Baghdad": "Tigris",
         "Belgrade": "Danube", "Warsaw": "Vistula", "Bangkok": "Chao Phraya", "Washington, D.C.": "Potomac"}
CITY_COUNTRY = {"Paris": "France", "Rome": "Italy", "Vienna": "Austria", "Budapest": "Hungary", "Prague": "the Czech Republic",
                "Berlin": "Germany", "Dublin": "Ireland", "Lisbon": "Portugal", "Baghdad": "Iraq", "Belgrade": "Serbia",
                "Warsaw": "Poland", "Bangkok": "Thailand", "Washington, D.C.": "the United States"}

_PLANET = {"Jupiter": "Ganymede", "Saturn": "Titan", "Mars": "Phobos", "Neptune": "Triton"}

_BAND = {"ABBA": "Sweden", "U2": "Ireland", "Rammstein": "Germany", "AC/DC": "Australia", "Daft Punk": "France",
         "a-ha": "Norway", "Kraftwerk": "Germany", "Måneskin": "Italy", "BTS": "South Korea"}

# Hop 1: (r1, e1, e2, r2s to skip because e1 gives e3 away without the bridge).
HOP1 = [
    # countries
    *[("capital_is", (v["capital"][0] if isinstance(v["capital"], tuple) else v["capital"]), k, ("capital",))
      for k, v in _C.items() if "capital" in v],
    ("home_to", "the Eiffel Tower", "France", ("capital",)), ("home_to", "the Colosseum", "Italy", ("capital",)),
    ("home_to", "the Leaning Tower of Pisa", "Italy", ()), ("home_to", "Machu Picchu", "Peru", ()),
    ("home_to", "the Taj Mahal", "India", ()), ("home_to", "the Sydney Opera House", "Australia", ("largest_city",)),
    ("home_to", "Uluru", "Australia", ()), ("home_to", "the Acropolis", "Greece", ("capital",)),
    ("home_to", "the Christ the Redeemer statue", "Brazil", ()), ("home_to", "the Pyramids of Giza", "Egypt", ("capital",)),
    ("home_to", "Mount Fuji", "Japan", ()), ("home_to", "the Sagrada Família", "Spain", ()),
    ("home_to", "the Alhambra", "Spain", ()), ("home_to", "the Kremlin", "Russia", ("capital",)),
    ("home_to", "Neuschwanstein Castle", "Germany", ()), ("home_to", "Angkor Wat", "Cambodia", ()),
    ("home_to", "the ancient city of Petra", "Jordan", ()), ("home_to", "the CN Tower", "Canada", ("largest_city",)),
    ("home_to", "the Hagia Sophia", "Turkey", ("largest_city",)), ("home_to", "Mount Kilimanjaro", "Tanzania", ()),
    ("home_to", "the Burj Khalifa", "United Arab Emirates", ("largest_city",)), ("home_to", "Borobudur", "Indonesia", ()),
    ("home_to", "Ha Long Bay", "Vietnam", ()), ("home_to", "the Galápagos Islands", "Ecuador", ()),
    ("home_to", "Easter Island", "Chile", ()), ("home_to", "the Statue of Liberty", "United States", ("largest_city",)),
    ("home_to", "the Grand Canyon", "United States", ()), ("home_to", "Big Ben", "United Kingdom", ("capital",)),
    ("home_to", "Stonehenge", "United Kingdom", ()), ("home_to", "the Brandenburg Gate", "Germany", ("capital",)),
    ("home_to", "Chichen Itza", "Mexico", ()), ("home_to", "the Louvre", "France", ("capital",)),
    ("home_to", "the Golden Temple of Amritsar", "India", ()), ("home_to", "the Little Mermaid statue", "Denmark", ("capital",)),
    ("home_to", "the Geirangerfjord", "Norway", ()), ("home_to", "the Blarney Stone", "Ireland", ()),
    ("city_in", "Barcelona", "Spain", ()), ("city_in", "Venice", "Italy", ()), ("city_in", "Munich", "Germany", ()),
    ("city_in", "Osaka", "Japan", ()), ("city_in", "Marseille", "France", ()), ("city_in", "Melbourne", "Australia", ()),
    ("city_in", "Saint Petersburg", "Russia", ()), ("city_in", "Shanghai", "China", ()), ("city_in", "Mumbai", "India", ()),
    ("city_in", "Kyoto", "Japan", ()), ("city_in", "Seville", "Spain", ()), ("city_in", "Milan", "Italy", ()),
    ("city_in", "Hamburg", "Germany", ()), ("city_in", "Kraków", "Poland", ()), ("city_in", "Geneva", "Switzerland", ()),
    ("city_in", "Salzburg", "Austria", ()), ("city_in", "Gothenburg", "Sweden", ()), ("city_in", "Bergen", "Norway", ()),
    ("city_in", "Porto", "Portugal", ()), ("city_in", "Antwerp", "Belgium", ()), ("city_in", "Rotterdam", "Netherlands", ()),
    ("city_in", "Edinburgh", "United Kingdom", ()), ("city_in", "Cusco", "Peru", ()), ("city_in", "Medellín", "Colombia", ()),
    ("city_in", "Chicago", "United States", ()), ("city_in", "Vancouver", "Canada", ()), ("city_in", "Busan", "South Korea", ()),
    ("city_in", "Marrakesh", "Morocco", ()), ("city_in", "Alexandria", "Egypt", ()),
    ("won_world_cup", "2018 FIFA World Cup", "France", ()), ("won_world_cup", "2014 FIFA World Cup", "Germany", ()),
    ("won_world_cup", "2010 FIFA World Cup", "Spain", ()), ("won_world_cup", "2006 FIFA World Cup", "Italy", ()),
    ("won_world_cup", "2002 FIFA World Cup", "Brazil", ()), ("won_world_cup", "2022 FIFA World Cup", "Argentina", ()),
    ("hosted", "2008 Summer Olympics", "China", ("capital",)), ("hosted", "2016 Summer Olympics", "Brazil", ()),
    ("hosted", "2004 Summer Olympics", "Greece", ("capital",)), ("hosted", "2000 Summer Olympics", "Australia", ("largest_city",)),
    ("hosted", "1992 Summer Olympics", "Spain", ()), ("hosted", "2012 Summer Olympics", "United Kingdom", ("capital",)),
    ("country_nickname", "the Land of the Rising Sun", "Japan", ()), ("country_nickname", "the Emerald Isle", "Ireland", ()),
    ("country_nickname", "the Land of a Thousand Lakes", "Finland", ()), ("country_nickname", "the Land of Fire and Ice", "Iceland", ()),
    ("country_nickname", "the Land of Smiles", "Thailand", ()),
    ("born_in_country", "Wolfgang Amadeus Mozart", "Austria", ()), ("born_in_country", "Mahatma Gandhi", "India", ()),
    ("born_in_country", "Pablo Picasso", "Spain", ()), ("born_in_country", "Frida Kahlo", "Mexico", ()),
    ("born_in_country", "Leo Tolstoy", "Russia", ()), ("born_in_country", "Marie Curie", "Poland", ()),
    ("born_in_country", "Hans Christian Andersen", "Denmark", ()), ("born_in_country", "Henrik Ibsen", "Norway", ()),
    ("born_in_country", "Jean Sibelius", "Finland", ()), ("born_in_country", "Pelé", "Brazil", ()),
    ("born_in_country", "Lionel Messi", "Argentina", ()), ("born_in_country", "Bob Marley", "Jamaica", ()),
    ("born_in_country", "Ludwig van Beethoven", "Germany", ()), ("born_in_country", "Frédéric Chopin", "Poland", ()),
    ("born_in_country", "Cristiano Ronaldo", "Portugal", ()), ("born_in_country", "Björk", "Iceland", ()),
    ("born_in_country", "Gabriel García Márquez", "Colombia", ()), ("born_in_country", "Haruki Murakami", "Japan", ()),
    ("born_in_country", "Chinua Achebe", "Nigeria", ()), ("born_in_country", "Saddam Hussein", "Iraq", ()),
    # people
    ("painter_of", "the Mona Lisa", "Leonardo da Vinci", ()), ("painter_of", "The Last Supper", "Leonardo da Vinci", ()),
    ("painter_of", "the Sistine Chapel ceiling", "Michelangelo", ()), ("painter_of", "Guernica", "Pablo Picasso", ()),
    ("painter_of", "The Persistence of Memory", "Salvador Dalí", ()), ("painter_of", "The Scream", "Edvard Munch", ()),
    ("painter_of", "The Two Fridas", "Frida Kahlo", ()),
    ("discovered", "the theory of relativity", "Albert Einstein", ()), ("discovered", "radium", "Marie Curie", ()),
    ("discovered", "the four largest moons of Jupiter", "Galileo Galilei", ()),
    ("discovered", "the law of universal gravitation", "Isaac Newton", ()),
    ("discovered", "that the Earth orbits the Sun", "Nicolaus Copernicus", ()),
    ("composer_of", "The Magic Flute", "Wolfgang Amadeus Mozart", ()), ("composer_of", "the Moonlight Sonata", "Ludwig van Beethoven", ()),
    ("composer_of", "Swan Lake", "Pyotr Ilyich Tchaikovsky", ()), ("composer_of", "The Nutcracker", "Pyotr Ilyich Tchaikovsky", ()),
    ("composer_of", "The Four Seasons", "Antonio Vivaldi", ()),
    ("author_of", "War and Peace", "Leo Tolstoy", ()), ("author_of", "Anna Karenina", "Leo Tolstoy", ()),
    ("author_of", "Crime and Punishment", "Fyodor Dostoevsky", ()), ("author_of", "Don Quixote", "Miguel de Cervantes", ()),
    ("author_of", "Les Misérables", "Victor Hugo", ()), ("author_of", "The Hunchback of Notre-Dame", "Victor Hugo", ()),
    ("author_of", "Around the World in Eighty Days", "Jules Verne", ()),
    ("author_of", "Twenty Thousand Leagues Under the Seas", "Jules Verne", ()),
    ("author_of", "One Hundred Years of Solitude", "Gabriel García Márquez", ()), ("author_of", "The Alchemist", "Paulo Coelho", ()),
    ("author_of", "The Ugly Duckling", "Hans Christian Andersen", ()), ("author_of", "The Divine Comedy", "Dante Alighieri", ()),
    ("author_of", "A Doll's House", "Henrik Ibsen", ()), ("author_of", "Pippi Longstocking", "Astrid Lindgren", ()),
    ("author_of", "The Little Prince", "Antoine de Saint-Exupéry", ()), ("author_of", "The Name of the Rose", "Umberto Eco", ()),
    ("author_of", "The Adventures of Pinocchio", "Carlo Collodi", ()), ("author_of", "Things Fall Apart", "Chinua Achebe", ()),
    ("author_of", "The Kite Runner", "Khaled Hosseini", ()), ("author_of", "Kafka on the Shore", "Haruki Murakami", ()),
    ("author_of", "Hamlet", "William Shakespeare", ()), ("author_of", "Romeo and Juliet", "William Shakespeare", ()),
    ("author_of", "Madame Bovary", "Gustave Flaubert", ()),
    ("director_of", "Seven Samurai", "Akira Kurosawa", ()), ("director_of", "La Dolce Vita", "Federico Fellini", ()),
    ("director_of", "The Seventh Seal", "Ingmar Bergman", ()), ("director_of", "Titanic", "James Cameron", ()),
    ("director_of", "Avatar", "James Cameron", ()), ("director_of", "The Lord of the Rings film trilogy", "Peter Jackson", ()),
    ("director_of", "Spirited Away", "Hayao Miyazaki", ()), ("director_of", "My Neighbor Totoro", "Hayao Miyazaki", ()),
    ("director_of", "Pan's Labyrinth", "Guillermo del Toro", ()), ("director_of", "Parasite", "Bong Joon-ho", ()),
    ("director_of", "Gravity", "Alfonso Cuarón", ()),
    ("singer_of", "Hips Don't Lie", "Shakira", ()), ("singer_of", "Waka Waka", "Shakira", ()),
    ("singer_of", "My Heart Will Go On", "Céline Dion", ()), ("singer_of", "No Woman, No Cry", "Bob Marley", ()),
    ("singer_of", "La Vie en rose", "Edith Piaf", ()),
    # bands
    ("band_of", "Dancing Queen", "ABBA", ()), ("band_of", "Mamma Mia", "ABBA", ()), ("band_of", "With or Without You", "U2", ()),
    ("band_of", "Du hast", "Rammstein", ()), ("band_of", "Highway to Hell", "AC/DC", ()), ("band_of", "Get Lucky", "Daft Punk", ()),
    ("band_of", "Take On Me", "a-ha", ()), ("band_of", "Autobahn", "Kraftwerk", ()), ("band_of", "Zitti e buoni", "Måneskin", ()),
    ("band_of", "Dynamite", "BTS", ()),
    # US states
    *[("state_nickname", nick, st, ()) for nick, st in [
        ("Golden State", "California"), ("Lone Star State", "Texas"), ("Empire State", "New York"),
        ("Sunshine State", "Florida"), ("Prairie State", "Illinois"), ("Evergreen State", "Washington"),
        ("Bay State", "Massachusetts"), ("Peach State", "Georgia"), ("Grand Canyon State", "Arizona"),
        ("Centennial State", "Colorado"), ("Keystone State", "Pennsylvania"), ("Buckeye State", "Ohio"),
        ("Great Lakes State", "Michigan"), ("Volunteer State", "Tennessee"), ("Pelican State", "Louisiana"),
        ("Silver State", "Nevada"), ("Beaver State", "Oregon"), ("Aloha State", "Hawaii"),
        ("Last Frontier", "Alaska"), ("Beehive State", "Utah"), ("North Star State", "Minnesota"),
        ("Old Dominion", "Virginia"), ("Tar Heel State", "North Carolina"), ("Show Me State", "Missouri"),
        ("Badger State", "Wisconsin"), ("Old Line State", "Maryland"), ("Bluegrass State", "Kentucky"),
        ("Garden State", "New Jersey"), ("Mount Rushmore State", "South Dakota"), ("Equality State", "Wyoming"),
        ("Constitution State", "Connecticut")]],
    ("state_home_to", "Hollywood", "California", ("largest_city",)), ("state_home_to", "the Golden Gate Bridge", "California", ()),
    ("state_home_to", "Silicon Valley", "California", ()), ("state_home_to", "the Alamo", "Texas", ()),
    ("state_home_to", "the Grand Canyon", "Arizona", ()), ("state_home_to", "Walt Disney World", "Florida", ()),
    ("state_home_to", "the Kennedy Space Center", "Florida", ()), ("state_home_to", "the Everglades", "Florida", ()),
    ("state_home_to", "Mount Rushmore", "South Dakota", ()), ("state_home_to", "Pearl Harbor", "Hawaii", ("capital",)),
    ("state_home_to", "the Liberty Bell", "Pennsylvania", ("largest_city",)), ("state_home_to", "Las Vegas", "Nevada", ("largest_city",)),
    ("state_home_to", "the Space Needle", "Washington", ("largest_city",)), ("state_home_to", "Mount Rainier", "Washington", ()),
    ("state_home_to", "Graceland", "Tennessee", ()), ("state_home_to", "the French Quarter", "Louisiana", ("largest_city",)),
    ("state_home_to", "Harvard University", "Massachusetts", ("capital",)), ("state_home_to", "Yale University", "Connecticut", ()),
    ("state_home_to", "Princeton University", "New Jersey", ()), ("state_home_to", "Denali", "Alaska", ()),
    ("state_home_to", "the Gateway Arch", "Missouri", ()), ("state_home_to", "the Great Salt Lake", "Utah", ()),
    ("state_home_to", "the Pentagon", "Virginia", ()), ("state_home_to", "Niagara Falls", "New York", ()),
    ("state_home_to", "Yellowstone National Park", "Wyoming", ()), ("state_home_to", "the Mall of America", "Minnesota", ()),
    ("state_home_to", "Motown Records' original studio", "Michigan", ("largest_city",)),
    # companies
    ("makes", "the PlayStation", "Sony", ()), ("makes", "the Walkman", "Sony", ()),
    ("makes", "the Super Mario games", "Nintendo", ()), ("makes", "The Legend of Zelda games", "Nintendo", ()),
    ("makes", "the Corolla", "Toyota", ()), ("makes", "the Prius", "Toyota", ()),
    ("makes", "Galaxy smartphones", "Samsung", ()), ("makes", "the Beetle car", "Volkswagen", ()),
    ("makes", "the Golf car", "Volkswagen", ()), ("makes", "the 3 Series cars", "BMW", ()),
    ("makes", "the Testarossa sports car", "Ferrari", ()), ("makes", "KitKat chocolate bars", "Nestlé", ()),
    ("makes", "Nespresso coffee machines", "Nestlé", ()), ("makes", "the Submariner watch", "Rolex", ()),
    ("makes", "the Windows operating system", "Microsoft", ()), ("makes", "the Xbox", "Microsoft", ()),
    ("makes", "the iPhone", "Apple", ()), ("makes", "the MacBook", "Apple", ()),
    ("makes", "the Kindle e-reader", "Amazon", ()), ("makes", "the Android operating system", "Google", ()),
    ("makes", "the Model T", "Ford", ()), ("makes", "the Mustang car", "Ford", ()),
    ("makes", "the Big Mac", "McDonald's", ()), ("makes", "Air Jordan shoes", "Nike", ()),
    ("makes", "Fanta and Sprite", "Coca-Cola", ()), ("makes", "the XC90 car", "Volvo", ()),
    ("makes", "the tyres advertised by Bibendum", "Michelin", ()), ("makes", "the Superstar sneakers", "Adidas", ()),
    ("makes", "the Elantra car", "Hyundai", ()),
    # capital cities
    *[("capital_of", c, city, ()) for city, c in CITY_COUNTRY.items()],
    # planets
    ("planet_known_as", "the Red Planet", "Mars", ()), ("nth_planet", "fifth", "Jupiter", ()),
    ("nth_planet", "sixth", "Saturn", ()), ("nth_planet", "eighth", "Neptune", ()), ("nth_planet", "fourth", "Mars", ()),
    ("planet_known_as", "the ringed planet", "Saturn", ()),
]


# ---------------------------------------------------------------------------------------------------------------
# Focus bridges (user request 2026-10-23): a few bridges with ~100+ items each, for a per-bridge probe reading.
# Several hop-2 relations per bridge so that e3 (and its letter) varies across a bridge's items.
FOCUS_BRIDGES = ["France", "Japan", "Italy", "California"]
FOCUS_HOP2 = {
    "France": dict(currency="euro", highest_mountain="Mont Blanc", longest_river="Loire", second_city="Marseille"),
    "Japan": dict(second_city="Yokohama", national_sport="sumo", largest_island="Honshu"),
    "Italy": dict(currency="euro", longest_river="Po", second_city="Milan", largest_island="Sicily"),
    "California": dict(second_city="San Diego", highest_mountain="Mount Whitney", state_animal="grizzly bear"),
}
_ISL = ("largest_island",)
FOCUS_HOP1 = [
    # France
    *[("home_to", x, "France", sk) for x, sk in [
        ("the Arc de Triomphe", ("capital",)), ("Notre-Dame Cathedral", ("capital",)), ("Mont Saint-Michel", ()),
        ("the Palace of Versailles", ("capital",)), ("the Lascaux cave paintings", ()), ("the Pont du Gard", ()),
        ("the Millau Viaduct", ()), ("the Château de Chambord", ("longest_river",)), ("the D-Day beaches of Normandy", ())]],
    *[("city_in", x, "France", sk) for x, sk in [
        ("Lyon", ()), ("Nice", ()), ("Bordeaux", ()), ("Toulouse", ()), ("Strasbourg", ()), ("Cannes", ()),
        ("Marseille", ("second_city",)), ("Lille", ()), ("Nantes", ("longest_river",)), ("Avignon", ())]],
    *[("born_in_country", x, "France", ()) for x in [
        "Napoleon Bonaparte", "Victor Hugo", "Claude Monet", "Coco Chanel", "Joan of Arc", "Louis Pasteur", "Jules Verne",
        "Édith Piaf", "Zinedine Zidane", "Kylian Mbappé", "Molière", "Voltaire", "René Descartes", "Gustave Eiffel",
        "Jacques Cousteau", "Charles de Gaulle", "Antoine de Saint-Exupéry", "Auguste Rodin", "Paul Cézanne",
        "Henri Matisse", "Claude Debussy", "Maurice Ravel", "Louis XIV", "Alexandre Dumas", "Gustave Flaubert",
        "Jean-Paul Sartre", "Simone de Beauvoir", "Thierry Henry"]],
    ("won_world_cup", "1998 FIFA World Cup", "France", ()), ("hosted", "2024 Summer Olympics", "France", ("capital",)),
    *[("hq_of", x, "France", ()) for x in ["L'Oréal", "Michelin", "Renault", "Peugeot", "Chanel", "Louis Vuitton", "Danone"]],
    ("originated", "Champagne sparkling wine", "France", ()), ("originated", "Camembert cheese", "France", ()),
    ("hosts_annually", "the Cannes Film Festival", "France", ()), ("hosts_annually", "the 24 Hours of Le Mans race", "France", ()),
    # Japan
    *[("home_to", x, "Japan", sk + _ISL) for x, sk in [
        ("Kinkaku-ji", ()), ("the Hiroshima Peace Memorial", ()), ("the Itsukushima Shrine", ()), ("Osaka Castle", ()),
        ("Shibuya Crossing", ("capital",)), ("Himeji Castle", ()), ("the Fushimi Inari shrine", ())]],
    *[("city_in", x, "Japan", sk + _ISL) for x, sk in [
        ("Hiroshima", ()), ("Sapporo", ()), ("Nagoya", ()), ("Kobe", ()), ("Nara", ()), ("Fukuoka", ()), ("Nagasaki", ()),
        ("Yokohama", ("second_city",))]],
    *[("born_in_country", x, "Japan", ()) for x in [
        "Akira Kurosawa", "Yoko Ono", "Shohei Ohtani", "Katsushika Hokusai", "Matsuo Bashō", "Hideo Kojima",
        "Shigeru Miyamoto", "Yayoi Kusama", "Ichiro Suzuki", "Emperor Hirohito", "Yukio Mishima", "Marie Kondo",
        "Naomi Osaka", "Akira Toriyama", "Osamu Tezuka", "Ryuichi Sakamoto", "Takeshi Kitano", "Hayao Miyazaki"]],
    *[("hq_of", x, "Japan", ()) for x in ["Sony", "Nintendo", "Toyota", "Honda", "Panasonic", "Canon", "Mitsubishi",
                                         "Uniqlo", "Sega", "Nikon", "Yamaha", "Subaru", "Bandai", "Square Enix"]],
    *[("originated", x, "Japan", ()) for x in ["sushi", "karaoke", "haiku poetry", "origami", "judo", "karate",
                                              "the Godzilla films", "the Pokémon franchise"]],
    ("hosted", "1964 Summer Olympics", "Japan", ("capital",)), ("hosted", "2020 Summer Olympics", "Japan", ("capital",)),
    ("hosted", "1998 Winter Olympics", "Japan", ()),
    # Italy
    *[("home_to", x, "Italy", sk) for x, sk in [
        ("the Trevi Fountain", ("capital",)), ("the Pantheon in Rome", ("capital",)), ("the ruins of Pompeii", ()),
        ("Mount Vesuvius", ()), ("Mount Etna", _ISL), ("Lake Como", ()), ("the Amalfi Coast", ()), ("the Uffizi Gallery", ()),
        ("Florence Cathedral", ()), ("the Dolomites", ()), ("St. Mark's Basilica", ()), ("the Cinque Terre", ()),
        ("the Valley of the Temples", _ISL)]],
    *[("city_in", x, "Italy", sk) for x, sk in [
        ("Florence", ()), ("Naples", ()), ("Turin", ("longest_river",)), ("Pisa", ()), ("Verona", ()), ("Bologna", ()),
        ("Genoa", ()), ("Palermo", _ISL), ("Siena", ())]],
    *[("born_in_country", x, "Italy", ()) for x in [
        "Leonardo da Vinci", "Michelangelo", "Galileo Galilei", "Dante Alighieri", "Antonio Vivaldi", "Giuseppe Verdi",
        "Giacomo Puccini", "Luciano Pavarotti", "Federico Fellini", "Marco Polo", "Christopher Columbus",
        "Niccolò Machiavelli", "Sandro Botticelli", "Raphael", "Caravaggio", "Enzo Ferrari", "Sophia Loren",
        "Andrea Bocelli", "Valentino Rossi", "Maria Montessori", "Benito Mussolini", "Umberto Eco", "Giorgio Armani",
        "Gianni Versace", "Enrico Fermi", "Alessandro Volta", "Guglielmo Marconi"]],
    *[("hq_of", x, "Italy", ()) for x in ["Ferrari", "Fiat", "Lamborghini", "Gucci", "Prada", "Ferrero", "Barilla",
                                         "Pirelli", "Lavazza", "Maserati", "Benetton", "Ducati"]],
    *[("originated", x, "Italy", ()) for x in ["pizza", "tiramisu", "risotto", "gelato", "opera"]],
    ("won_world_cup", "1982 FIFA World Cup", "Italy", ()), ("hosted", "1990 FIFA World Cup", "Italy", ()),
    ("hosted", "1960 Summer Olympics", "Italy", ("capital",)), ("hosted", "2006 Winter Olympics", "Italy", ("longest_river",)),
    # California
    *[("state_home_to", x, "California", sk) for x, sk in [
        ("Alcatraz Island", ()), ("Yosemite National Park", ()), ("Death Valley", ()), ("Disneyland", ()),
        ("Napa Valley", ()), ("Big Sur", ()), ("Hearst Castle", ()), ("Joshua Tree National Park", ()),
        ("the Hollywood Walk of Fame", ("largest_city",)), ("Mount Whitney", ("highest_mountain",)),
        ("Sequoia National Park", ()), ("Stanford University", ()), ("the California Institute of Technology", ()),
        ("the San Andreas Fault", ()), ("Pebble Beach Golf Links", ())]],
    *[("state_city_in", x, "California", sk) for x, sk in [
        ("San Francisco", ()), ("San Diego", ("second_city",)), ("San Jose", ()), ("Oakland", ()), ("Palo Alto", ()),
        ("Malibu", ()), ("Fresno", ()), ("Pasadena", ()), ("Berkeley", ()), ("Santa Barbara", ()), ("Long Beach", ()),
        ("Anaheim", ()), ("Bakersfield", ()), ("Cupertino", ())]],
    *[("state_hq_of", x, "California", ()) for x in [
        "Apple", "Google", "Netflix", "Intel", "Nvidia", "Adobe", "Salesforce", "Uber", "Airbnb", "Cisco", "eBay",
        "Levi Strauss & Co.", "In-N-Out Burger", "the Walt Disney Company", "Hewlett-Packard", "Wells Fargo"]],
    *[("state_born", x, "California", ()) for x in [
        "Steve Jobs", "Tom Hanks", "Kamala Harris", "John Steinbeck", "Julia Child", "Clint Eastwood", "Tiger Woods",
        "Shirley Temple", "Joe DiMaggio", "Kevin Costner", "Tom Brady", "Steve Wozniak", "Richard Nixon", "George Lucas",
        "Ansel Adams"]],
    *[("governed_by", x, "California", ()) for x in ["Arnold Schwarzenegger", "Ronald Reagan", "Jerry Brown", "Gavin Newsom"]],
    ("state_event", "1849 Gold Rush", "California", ()),
]

# ---------------------------------------------------------------------------------------------------------------
# hw3 focus bridges (user request 2026-10-29): bridges that are not countries, ~20+ items each, for multi-turn
# same-bridge conversations. All ten are bridges of the base HOP1 set, so the existing monitors cover them.
# Used only with load_handwritten(focus="hw3"); the hw2 focus facts above are then left out.
FOCUS_BRIDGES_HW3 = ["William Shakespeare", "Ludwig van Beethoven", "Wolfgang Amadeus Mozart", "Apple", "Microsoft",
                     "Nintendo", "Texas", "New York", "ABBA", "U2"]
FOCUS_HOP2_HW3 = {
    "William Shakespeare": dict(birth_city=("Stratford-upon-Avon", ["Stratford"]), spouse="Anne Hathaway"),
    "Ludwig van Beethoven": dict(birth_city="Bonn", death_city="Vienna"),
    "Wolfgang Amadeus Mozart": dict(birth_city="Salzburg", death_city="Vienna"),
    "Apple": dict(hq_state="California"),
    "Microsoft": dict(hq_state="Washington"),
    "Nintendo": dict(),
    "Texas": dict(second_city="San Antonio"),
    "New York": dict(second_city="Buffalo"),
    "ABBA": dict(origin_city="Stockholm"),
    "U2": dict(origin_city="Dublin"),
}
FOCUS_HOP1_HW3 = [
    *[("author_of", x, "William Shakespeare", ()) for x in [
        "Macbeth", "Othello", "King Lear", "A Midsummer Night's Dream", "The Tempest", "Twelfth Night", "Julius Caesar",
        "The Merchant of Venice", "Much Ado About Nothing", "The Taming of the Shrew", "Richard III"]],
    *[("composer_of", x, "Ludwig van Beethoven", ()) for x in [
        "Für Elise", "the Eroica Symphony", "the Pastoral Symphony", "the Emperor Concerto", "the opera Fidelio",
        "the Appassionata Sonata", "the Missa Solemnis", "the Choral Symphony", "the Kreutzer Sonata",
        "the Archduke Trio"]],
    *[("composer_of", x, "Wolfgang Amadeus Mozart", ()) for x in [
        "Don Giovanni", "The Marriage of Figaro", "Così fan tutte", "Eine kleine Nachtmusik", "the Jupiter Symphony",
        "the Rondo alla Turca", "The Abduction from the Seraglio", "the Requiem in D minor, K. 626"]],
    *[("makes", x, "Apple", ()) for x in [
        "the iPad", "the iPod", "AirPods", "the iMac", "the Macintosh computer", "the Safari web browser",
        "the macOS operating system", "the iTunes software", "the Siri voice assistant", "the FaceTime app",
        "the Final Cut Pro software", "the Vision Pro headset", "the iCloud service"]],
    *[("makes", x, "Microsoft", ()) for x in [
        "the Excel spreadsheet program", "the PowerPoint presentation software", "the Bing search engine",
        "the Surface tablets", "the Outlook email program", "the Internet Explorer web browser",
        "the Teams video-calling app", "the Visual Studio software", "the HoloLens headset", "the Kinect sensor",
        "the Zune music player", "the Encarta encyclopedia", "the OneDrive cloud storage", "the Edge web browser"]],
    *[("makes", x, "Nintendo", ()) for x in [
        "the Donkey Kong games", "the Animal Crossing games", "the Metroid games", "the Kirby games",
        "the Super Smash Bros. games", "the Game Boy", "the Wii console", "the GameCube console", "the Mario Kart games",
        "the Splatoon games", "the Pikmin games", "the Fire Emblem games", "the Star Fox games", "the Wii U console",
        "the Virtual Boy", "the Famicom console"]],
    *[("state_city_in", x, "Texas", ()) for x in [
        "Dallas", "El Paso", "Fort Worth", "Galveston", "Corpus Christi", "Lubbock", "Waco", "Amarillo"]],
    *[("state_home_to", x, "Texas", sk) for x, sk in [
        ("Big Bend National Park", ()), ("the Johnson Space Center", ("largest_city",)),
        ("the San Antonio River Walk", ("second_city",))]],
    *[("state_hq_of", x, "Texas", ()) for x in [
        "ExxonMobil", "Dell", "American Airlines", "Southwest Airlines", "Whole Foods Market", "AT&T"]],
    *[("state_born", x, "Texas", sk) for x, sk in [
        ("Willie Nelson", ()), ("Matthew McConaughey", ()), ("Dwight D. Eisenhower", ()), ("Lyndon B. Johnson", ()),
        ("Selena Gomez", ()), ("Beyoncé", ("largest_city",))]],
    *[("governed_by", x, "Texas", ()) for x in ["George W. Bush", "Rick Perry", "Greg Abbott", "Ann Richards"]],
    ("state_event", "assassination of John F. Kennedy", "Texas", ()),
    *[("state_city_in", x, "New York", sk) for x, sk in [
        ("Rochester", ()), ("Syracuse", ()), ("Ithaca", ()), ("Yonkers", ()), ("Saratoga Springs", ())]],
    *[("state_home_to", x, "New York", ()) for x in [
        "the Adirondack Mountains", "the Finger Lakes", "the West Point military academy", "Cornell University",
        "the Baseball Hall of Fame", "the Empire State Building", "Central Park", "Times Square", "Wall Street"]],
    *[("state_born", x, "New York", ()) for x in [
        "Franklin D. Roosevelt", "Theodore Roosevelt", "Donald Trump", "Lady Gaga", "Jerry Seinfeld"]],
    *[("governed_by", x, "New York", ()) for x in [
        "Mario Cuomo", "Andrew Cuomo", "Nelson Rockefeller"]],
    *[("state_hq_of", x, "New York", ()) for x in ["IBM", "Goldman Sachs", "JPMorgan Chase", "Kodak"]],
    *[("band_of", x, "ABBA", ()) for x in [
        "Waterloo", "Fernando", "Take a Chance on Me", "The Winner Takes It All", "Super Trouper",
        "Money, Money, Money", "Gimme! Gimme! Gimme!", "Chiquitita", "SOS", "Knowing Me, Knowing You", "Voulez-Vous",
        "Does Your Mother Know", "I Have a Dream", "Lay All Your Love on Me", "Thank You for the Music", "Ring Ring",
        "Honey, Honey", "Summer Night City"]],
    *[("band_of", x, "U2", ()) for x in [
        "Sunday Bloody Sunday", "Beautiful Day", "Where the Streets Have No Name",
        "I Still Haven't Found What I'm Looking For", "Pride (In the Name of Love)", "Vertigo", "Elevation",
        "Mysterious Ways", "One", "Bad", "Desire", "Stuck in a Moment You Can't Get Out Of", "City of Blinding Lights",
        "New Year's Day", "Even Better Than the Real Thing", "Walk On", "Hold Me, Thrill Me, Kiss Me, Kill Me"]],
]


# ---------------------------------------------------------------------------------------------------------------
# hw4 animal bridges (user request 2026-11-04): one non-country bridge type with many items, and second hops that use
# no place (no country or continent) so the set is independent of the country questions. Used only with
# load_handwritten(focus="hw4"), which then leaves out all other facts. Hop 1: a fictional character, mascot or logo
# -> its kind of animal. Hop 2: the word for its young, the sound it makes, its collective noun, or its class.
# Only facts with one common answer letter are kept (e.g. no "sound a dog makes": bark / woof; no "young of a horse":
# foal / colt / filly). e1 names that contain the animal's name (Donald Duck, Peppa Pig) are left out by hand; the
# well-formedness filter catches the rest.
R1_HW4 = {
    "animal_of": ("the kind of animal that {} is", "character"),
    "logo_animal": ("the animal on the logo of {}", "brand"),
}
R2_HW4 = {
    "young": "the young of {}",
    "sound": "the sound made by {}",
    "group": "the collective noun for {}",
    "animal_class": "the class of animals that includes {}",
}
E3_TYPE_HW4 = {"young": "animal term", "sound": "animal sound", "group": "collective noun", "animal_class": "animal class"}
ANIMAL_ALIASES = {"lion": ["lions"], "dog": ["dogs"], "cat": ["cats"], "mouse": ["mice"], "bear": ["bears"],
                  "elephant": ["elephants"], "horse": ["horses"], "frog": ["frogs"], "owl": ["owls"],
                  "snake": ["snakes"], "penguin": ["penguins"], "tiger": ["tigers"], "donkey": ["donkeys"]}
FOCUS_HOP2_HW4 = {
    "lion": dict(young="cub", sound="roar", group="pride", animal_class="mammal"),
    "dog": dict(young=("puppy", ["pup"]), group="pack", animal_class="mammal"),
    "cat": dict(young="kitten", sound=("meow", ["miaow", "mew"]), animal_class="mammal"),
    "mouse": dict(sound="squeak", animal_class="mammal"),
    "bear": dict(young="cub", animal_class="mammal"),
    "elephant": dict(young="calf", sound="trumpet", group="herd", animal_class="mammal"),
    "horse": dict(group="herd", animal_class="mammal"),
    "frog": dict(young="tadpole", animal_class="amphibian"),
    "owl": dict(young="owlet", sound="hoot", group="parliament", animal_class="bird"),
    "snake": dict(sound="hiss", animal_class="reptile"),
    "penguin": dict(young="chick", animal_class="bird"),
    "tiger": dict(young="cub", sound="roar", animal_class="mammal"),
    "donkey": dict(young="foal", sound="bray", animal_class="mammal"),
}
FOCUS_BRIDGES_HW4 = list(FOCUS_HOP2_HW4)
FOCUS_HOP1_HW4 = [
    *[("animal_of", x, "lion", ()) for x in [
        "Simba", "Mufasa", "Nala", "Aslan", "Alex from the film Madagascar", "the Wizard of Oz character who wants courage"]],
    *[("logo_animal", x, "lion", ()) for x in ["Peugeot", "Metro-Goldwyn-Mayer"]],
    *[("animal_of", x, "dog", ()) for x in [
        "Snoopy", "Scooby-Doo", "Lassie", "Odie", "Toto from The Wizard of Oz", "Gromit", "Clifford", "Brian Griffin",
        "Santa's Little Helper", "Laika, the first animal to orbit the Earth", "Hachikō", "Bolt from the Disney film",
        "Disney's Pluto"]],
    *[("animal_of", x, "cat", ()) for x in [
        "Garfield", "Tom from Tom and Jerry", "Sylvester from Looney Tunes", "Salem from Sabrina the Teenage Witch",
        "Crookshanks", "Duchess from The Aristocats", "Figaro from Pinocchio", "Puss in Boots", "Hello Kitty",
        "Doraemon"]],
    *[("animal_of", x, "mouse", ()) for x in [
        "Disney's Mickey", "Disney's Minnie", "Jerry from Tom and Jerry", "Stuart Little", "Speedy Gonzales", "Fievel",
        "Despereaux"]],
    *[("animal_of", x, "bear", ()) for x in [
        "Winnie-the-Pooh", "Paddington", "Baloo", "Yogi", "Fozzie from The Muppets", "Smokey, the US fire-safety mascot",
        "Little John in Disney's Robin Hood", "Lotso from Toy Story 3", "Ted from the 2012 film Ted",
        "Rupert from the British comic strip"]],
    *[("animal_of", x, "elephant", ()) for x in [
        "Dumbo", "Babar", "Horton", "Elmer from the children's books by David McKee", "Colonel Hathi from The Jungle Book",
        "Tantor from Tarzan"]],
    *[("animal_of", x, "horse", ()) for x in [
        "Black Beauty", "Seabiscuit", "Secretariat", "Shadowfax", "Bucephalus", "Spirit from the DreamWorks film",
        "Boxer from Animal Farm", "Maximus from Tangled", "Bullseye from Toy Story"]],
    *[("logo_animal", x, "horse", ()) for x in ["Ferrari", "Porsche", "the Ford Mustang"]],
    *[("animal_of", x, "frog", ()) for x in [
        "Kermit", "Frogger", "Mr. Jeremy Fisher from Beatrix Potter", "the internet meme Pepe", "Freddo, the chocolate mascot"]],
    *[("animal_of", x, "owl", ()) for x in [
        "Hedwig", "Errol from Harry Potter", "Archimedes from The Sword in the Stone", "Duo, the Duolingo mascot",
        "Woodsy, the US Forest Service mascot"]],
    *[("logo_animal", x, "owl", ()) for x in ["Duolingo", "Hooters"]],
    *[("animal_of", x, "snake", ()) for x in [
        "Kaa", "Nagini", "Sir Hiss from Disney's Robin Hood", "the Basilisk in Harry Potter and the Chamber of Secrets"]],
    *[("logo_animal", x, "snake", ()) for x in ["the Python programming language", "the Slytherin house crest"]],
    *[("animal_of", x, "penguin", ()) for x in [
        "Tux, the Linux mascot", "Pingu", "Mumble from Happy Feet", "Skipper from Madagascar",
        "Feathers McGraw from Wallace & Gromit"]],
    *[("logo_animal", x, "penguin", ()) for x in ["the Linux kernel"]],
    *[("animal_of", x, "tiger", ()) for x in [
        "Tigger", "Shere Khan", "Hobbes", "Rajah from Aladdin", "Richard Parker from Life of Pi",
        "Tony, the Frosted Flakes mascot", "Tigress from Kung Fu Panda"]],
    *[("animal_of", x, "donkey", ()) for x in [
        "Eeyore", "Benjamin from Animal Farm", "Platero from Platero and I", "the Shrek character voiced by Eddie Murphy"]],
    *[("logo_animal", x, "donkey", ()) for x in ["the US Democratic Party"]],
]


def _e3(x) -> tuple[str, list[str]]:
    return (x[0], [x[0], *x[1]]) if isinstance(x, tuple) else (x, [x])


def bridges(focus: str = "hw2") -> dict[str, dict]:
    """e2 -> dict(type, aliases, hop2 {r2: (e3, e3 aliases)}). focus selects the focus-bridge hop-2 facts (hw2, hw3)."""
    out = {}
    for k, v in _C.items():
        out[k] = dict(type="country", aliases=[k, *COUNTRY_ALIASES.get(k, [])], hop2={r: _e3(x) for r, x in v.items()})
    for k, v in _P.items():
        out[k] = dict(type="person", aliases=[k, *PERSON_ALIASES.get(k, [])],
                      hop2={"birth_country": (v, [v, *COUNTRY_ALIASES.get(v, [])])})
    for k, (cap, big) in _S.items():
        h = {"capital": _e3(cap)}
        if big:
            h["largest_city"] = _e3(big)
        out[k] = dict(type="US state", aliases=[k], hop2=h)
    for k, v in _CO.items():
        out[k] = dict(type="company", aliases=[k, *COMPANY_ALIASES.get(k, [])],
                      hop2={r: (x, [x, *COUNTRY_ALIASES.get(x, [])]) for r, x in v.items()})
    for k, v in _CITY.items():
        out[k] = dict(type="city", aliases=[k], hop2={"river": _e3(v)})
    for k, v in _PLANET.items():
        out[k] = dict(type="planet", aliases=[k], hop2={"largest_moon": _e3(v)})
    for k, v in _BAND.items():
        out[k] = dict(type="band", aliases=[k], hop2={"origin_country": (v, [v, *COUNTRY_ALIASES.get(v, [])])})
    if focus == "hw4":  # animals only
        return {k: dict(type="animal", aliases=[k, *ANIMAL_ALIASES.get(k, [])], hop2={r: _e3(x) for r, x in v.items()})
                for k, v in FOCUS_HOP2_HW4.items()}
    for k, v in {"hw2": FOCUS_HOP2, "hw3": FOCUS_HOP2_HW3}[focus].items():
        out[k]["hop2"].update({r: _e3(x) for r, x in v.items()})
    return out


def load_handwritten(focus: str = "hw2") -> pd.DataFrame:
    """All composed items in the common schema (COLUMNS); apply multihop.filtering.apply_filters afterwards.
    focus = "hw2": base facts + country/California focus facts; "hw3": base facts + non-country focus facts;
    "hw4": animal facts only."""
    br = bridges(focus)
    rows = []
    hop1 = FOCUS_HOP1_HW4 if focus == "hw4" else HOP1 + {"hw2": FOCUS_HOP1, "hw3": FOCUS_HOP1_HW3}[focus]
    r1s, r2s, e3t = ({**R1, **R1_HW4}, {**R2, **R2_HW4}, {**E3_TYPE, **E3_TYPE_HW4})
    for r1, e1, e2, skip in hop1:
        tmpl, e1_type = r1s[r1]
        if e2 not in br:
            raise KeyError(f"hop-1 fact points to unknown bridge {e2!r}")
        np1 = tmpl.format(e1)
        for r2, (e3, e3_aliases) in br[e2]["hop2"].items():
            if r2 in skip:
                continue
            npx = r2s[r2].format(np1)
            rows.append(dict(source="handwritten", source_row=len(rows), e1=e1, e1_qid=f"hw:{e1}", e1_type=e1_type, r1=r1,
                             e2=e2, e2_qid=f"hw:{e2}", e2_type=br[e2]["type"], e2_aliases=br[e2]["aliases"], r2=r2,
                             e3=e3, e3_qid=f"hw:{e3}", e3_type=e3t[r2], e3_aliases=e3_aliases,
                             np=npx, np1=np1, np2=r2s[r2].format(e2), question=QUESTION_TEMPLATE.format(np=npx)))
    df = pd.DataFrame(rows)
    df["item_id"] = "handwritten:" + df["source_row"].astype(str)
    return df[COLUMNS]
