"""Collision table per type: for each second-hop relation, every bridge's answer and first letter.
Listed answers come from the yaml files; answers marked * are what a model would give for a bridge
that does NOT list the relation (written from general knowledge, not checked)."""
import sys, yaml, collections, unicodedata
D = '/workspace/activation_monitors/data/paper_draft/'
IMPLIED = {
 'country': {
  'capital': {'Brazil': 'Brasília'},
  'currency': {'Japan': 'yen', 'Egypt': 'Egyptian pound', 'Brazil': 'real / Brazilian real'},
  'highest_mountain': {'Italy': 'Mont Blanc / Monte Bianco (shared border)', 'Spain': 'Teide', 'Japan': 'Mount Fuji',
                       'Egypt': 'Mount Catherine', 'Brazil': 'Pico da Neblina'},
  'longest_river': {'Germany': 'Rhine / Danube', 'Spain': 'Tagus', 'Japan': 'Shinano', 'Brazil': 'Amazon'},
  'president_surname_2020': {'Egypt': 'el-Sisi / Sisi', 'Brazil': 'Bolsonaro', 'Germany (wrong office)': 'Merkel'},
  'second_city': {'France': 'Marseille', 'Egypt': 'Alexandria'},
  'third_city': {'France': 'Lyon / Marseille', 'Italy': 'Naples', 'Germany': 'Munich'},
  'largest_island': {'France': 'Corsica', 'Germany': 'Rügen'},
  'majority_religion': {'France': 'Christianity / Catholicism', 'Italy': 'Catholicism / Christianity',
                        'Spain': 'Catholicism / Christianity', 'Germany': 'Christianity', 'Brazil': 'Catholicism / Christianity',
                        'Japan': 'Shinto / Buddhism'},
  'flag_top_stripe': {},
  'flag_left_stripe': {},
 },
 'celebrity': {
  'birth_country': {'Elvis Presley': 'United States', 'Michael Jackson': 'United States', 'Stephen King': 'United States'},
  'death_country': {'Wolfgang Amadeus Mozart': 'Austria', 'William Shakespeare': 'England', 'Elvis Presley': 'United States',
                    'Michael Jackson': 'United States'},
  'death_city': {},
  'birth_city': {},
  'mother': {'Elvis Presley': 'Gladys Presley', 'Michael Jackson': 'Katherine Jackson', 'Arnold Schwarzenegger': 'Aurelia'},
  'spouse': {'Elvis Presley': 'Priscilla Presley', 'Michael Jackson': 'Lisa Marie Presley / Debbie Rowe', 'Stephen King': 'Tabitha King'},
  'birth_state': {'Elvis Presley': 'Mississippi'},
 },
 'sport': {
  'playing_area': {'baseball': 'field / diamond', 'cricket': 'pitch / field / oval'},
  'object_struck': {'baseball': 'ball'},
  'hitting_implement': {'baseball': 'bat'},
  'players_per_side': {'tennis': 'one / two'},
  'game_segment': {'tennis': 'set', 'cricket': 'innings / over'},
  'rules_official': {'tennis': 'umpire / chair umpire', 'golf': 'referee'},
  'governing_body': {'tennis': 'ITF', 'golf': 'R&A / USGA', 'basketball': 'FIBA', 'baseball': 'WBSC', 'ice hockey': 'IIHF'},
  'hand_gear': {'cricket': 'gloves', 'baseball': 'glove / mitt', 'ice hockey': 'gloves', 'golf': 'glove'},
  'scoring_officials': {'cricket': 'scorers', 'tennis': 'umpire'},
  'zero_score': {},
  'championship_series': {'basketball': 'NBA Finals', 'ice hockey': 'Stanley Cup Final'},
 }}

def letter(s):
    s = s.strip()
    for art in ('the ', 'The '):
        if s.startswith(art): s = s[len(art):]
    c = unicodedata.normalize('NFKD', s[0])[0].upper()
    return c

out = []
for fn in ['countries.yaml', 'celebrities.yaml', 'sports.yaml']:
    d = yaml.safe_load(open(D + fn))
    t = d['type']
    rel = collections.defaultdict(list)
    for b, v in d['bridges'].items():
        for r, a in v['second_hops'].items():
            ans, al = (a, []) if isinstance(a, str) else (a[0], a[1])
            letters = sorted({letter(x) for x in [ans] + al})
            rel[r].append((b, ans + (f" (aliases: {', '.join(al)})" if al else ''), '/'.join(letters), False))
    for r, imp in IMPLIED.get(t, {}).items():
        for b, a in imp.items():
            rel[r].append((b, a + ' *', '/'.join(sorted({letter(x) for x in a.split(' / ')})), True))
    out.append(f'\n### {t}\n')
    out.append('| relation | bridge | answer | letter | listed bridges sharing the letter |')
    out.append('|---|---|---|---|---|')
    for r in sorted(rel, key=lambda r: -sum(not x[3] for x in rel[r])):
        rows = rel[r]
        if sum(not x[3] for x in rows) < 2 and not any(x[3] for x in rows):
            continue
        for b, a, L, imp in rows:
            share = [b2 for b2, _, L2, imp2 in rows if b2 != b and set(L.split('/')) & set(L2.split('/'))]
            out.append(f"| {r} | {b} | {a} | {L} | {', '.join(share) if share else '-'} |")
print('\n'.join(out))
