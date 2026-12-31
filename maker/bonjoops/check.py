"""Bonjoops: ask the free AI for a "one French word, two meanings" story, then check it.
If the AI fails, a ready story from our own bank is used, so a reel still comes out."""
import random, re, unicodedata

SCENES = ['street', 'dining', 'entry', 'door', 'night']
OTHERS = ['MADAME', 'PAPA', 'MAMIE']

# our own checked stories (also the AI's examples)
BANK = [
    dict(word='avocat', word_en='lawyer', trap='avocat', trap_en='avocado', emoji_word='\U0001f9d1\u200d\u2696\ufe0f', emoji_trap='\U0001f951',
         scene='street', other='MADAME', hook='When you need a LAWYER in France',
         max_fr="Vite ! Il me faut un avocat !", max_en="Quick! I need a lawyer!",
         other_fr="Un avocat ? Tiens, en voilà dix !", other_en="An avocado? Here, have ten!",
         punch="He needed a lawyer. He got guacamole.", question="Lawyer or avocado: which one do YOU need today?"),
    dict(word='poisson', word_en='fish', trap='poison', trap_en='poison', emoji_word='\U0001f41f', emoji_trap='\u2620\ufe0f',
         scene='dining', other='PAPA', hook='One letter can ruin your dinner in France',
         max_fr="Je voudrais du poison, s'il vous plaît.", max_en="I would like some poison, please.",
         other_fr="Du poison ? Pour qui ?", other_en="Poison? For who?",
         punch="He wanted fish. He ordered poison.", question="Poisson or poison: which one is the fish?"),
    dict(word='cheveux', word_en='hair', trap='chevaux', trap_en='horses', emoji_word='\U0001f487', emoji_trap='\U0001f40e',
         scene='entry', other='MAMIE', hook='When you try to compliment Grandma in French',
         max_fr="J'adore tes chevaux !", max_en="I love your horses!",
         other_fr="Mes chevaux ? Ils sont dans le jardin !", other_en="My horses? They're in the garden!",
         punch="He meant her hair. Now he owns three horses.", question="Cheveux or chevaux: which one is hair?"),
    dict(word='glace', word_en='ice cream', trap='glace', trap_en='mirror', emoji_word='\U0001f366', emoji_trap='\U0001fa9e',
         scene='street', other='MADAME', hook='Ordering ice cream in France be like',
         max_fr="Une glace, s'il vous plaît !", max_en="An ice cream, please!",
         other_fr="Une glace ? Regarde-toi !", other_en="A mirror? Look at yourself!",
         punch="He wanted dessert. He got a reality check.", question="What would you want: ice cream or a mirror?"),
    dict(word='pêche', word_en='peach', trap='pêche', trap_en='fishing', emoji_word='\U0001f351', emoji_trap='\U0001f3a3',
         scene='street', other='PAPA', hook='When you tell Dad you love peaches',
         max_fr="J'adore la pêche !", max_en="I love peaches!",
         other_fr="La pêche ? On part à cinq heures !", other_en="Fishing? We leave at five!",
         punch="He wanted fruit. Now he's on a boat at 5 AM.", question="Peaches or fishing: which do you love more?"),
    dict(word='vol', word_en='flight', trap='vol', trap_en='theft', emoji_word='\u2708\ufe0f', emoji_trap='\U0001f6a8',
         scene='street', other='MADAME', hook='Saying "my flight" in France be like',
         max_fr="Mon vol est annulé !", max_en="My flight is cancelled!",
         other_fr="Un vol ? J'appelle la police !", other_en="A theft? I'm calling the police!",
         punch="Same word. Very different day.", question="Flight or theft: which one did you hear first?"),
    dict(word="l'addition", word_en='the bill', trap="l'addition", trap_en='a maths sum', emoji_word='\U0001f9fe', emoji_trap='\u2795',
         scene='dining', other='PAPA', hook='Asking for the bill in France',
         max_fr="L'addition, s'il vous plaît !", max_en="The bill, please!",
         other_fr="Deux plus deux ? Tu as dix secondes !", other_en="Two plus two? You have ten seconds!",
         punch="He wanted to pay. He got a maths test.", question="Two plus two: comment the answer in French!"),
]

SYSTEM = """You write tiny comedy scripts for "Bonjoops", an Instagram page that teaches beginner French with a flat cartoon.
FORMAT "one word, two meanings": MAX (an English speaker learning French) uses a French word. Another person (MADAME, PAPA or MAMIE)
takes the OTHER meaning (or a word that sounds almost the same), and the wrong thing really happens.
RULES
- Use a REAL French word with two real meanings, or two real French words that sound alike. Check meaning and spelling. Write every accent.
- French lines: beginner level, 3 to 8 words, correct French, put a space before ? and !
- English lines say exactly what the French line means.
- hook: 4 to 9 English words that show the joke in the first second.
- punch: one dry, funny English line, under 12 words.
- question: an easy question everybody can answer in the comments.
- Clean for all ages: no gore, sex, alcohol, politics, real people, brands.
- emoji_word and emoji_trap: ONE emoji each that shows the two meanings.
EXAMPLES:
"""


def schema():
    s = lambda: {"type": "string"}
    props = {k: s() for k in ['word', 'word_en', 'trap', 'trap_en', 'emoji_word', 'emoji_trap', 'hook', 'max_fr', 'max_en',
                              'other_fr', 'other_en', 'punch', 'question', 'caption', 'comment']}
    props['scene'] = {"type": "string", "enum": SCENES}
    props['other'] = {"type": "string", "enum": OTHERS}
    return {"type": "object", "properties": props, "required": list(props)}


def plain(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()


def clean(s, n=120):
    s = re.sub(r'\s+', ' ', str(s or '').replace('"', '').replace('*', '')).strip()
    return s[:n]


def one_emoji(s, default):
    s = str(s or '').strip()
    if not s:
        return default
    out = s[0]
    for c in s[1:]:
        if c in ('\u200d', '\ufe0f') or (out[-1] == '\u200d'):
            out += c
        else:
            break
    return out if ord(out[0]) > 0x2000 else default


def fr_space(s):
    s = re.sub(r'\s*([?!])', r' \1', s)
    return re.sub(r'\s+', ' ', s).strip()


def fix(r):
    d = {}
    for k in ['word', 'word_en', 'trap', 'trap_en', 'hook', 'max_en', 'other_en', 'punch', 'question']:
        d[k] = clean(r.get(k), 90)
    d['max_fr'] = fr_space(clean(r.get('max_fr'), 70))
    d['other_fr'] = fr_space(clean(r.get('other_fr'), 70))
    d['emoji_word'] = one_emoji(r.get('emoji_word'), '\u2705')
    d['emoji_trap'] = one_emoji(r.get('emoji_trap'), '\u2753')
    d['scene'] = r.get('scene') if r.get('scene') in SCENES else 'street'
    d['other'] = r.get('other') if r.get('other') in OTHERS else 'MADAME'
    if not d['trap']:
        d['trap'] = d['word']
    need = ['word', 'word_en', 'trap_en', 'max_fr', 'max_en', 'other_fr', 'other_en', 'punch', 'question']
    if any(not d[k] for k in need) or len(d['word']) > 30:
        return None
    if not d['hook']:
        d['hook'] = f'Saying {d["word"]} in France be like'
    cap = clean(r.get('caption'), 220)
    if not cap or re.search(r'\btag\b', cap, re.I):
        cap = f'{d["word"]} = {d["word_en"]}... and {d["trap_en"]}.'
    d['caption'] = cap + ('\n\nYour turn: ' + d['question'] if d['question'] not in cap else '') + '\n\n#learnfrench #frenchwords #french #bonjoops #frenchforbeginners'
    d['comment'] = clean(r.get('comment'), 200) or 'Which French word should we do next?'
    d['title'] = f'{d["word"]}: {d["word_en"]} or {d["trap_en"]}?'
    return d


def from_bank(prompt):
    p = plain(prompt)
    for b in BANK:
        if plain(b['word']).strip("l'") in p or plain(b['trap']) in p or b['word_en'] in p or b['trap_en'] in p:
            return dict(b)
    return dict(random.choice(BANK))


def write(prompt, use_ai=True):
    raw = None
    if use_ai and not re.fullmatch(r'\s*(surprise me|random|anything)?\s*', prompt.lower()):
        from brain import ask
        import json
        ex = '\n'.join(json.dumps({k: v for k, v in b.items()}, ensure_ascii=False) for b in BANK[:3])
        user = (f'Request from the page owner: "{prompt}"\nWrite one story as JSON. If the request names a French word, use it. '
                f'If it names a situation, find a good French word with two meanings for it.')
        try:
            raw = ask(SYSTEM + ex, user, schema(), .7)
        except Exception as e:
            print('script writer failed, using a story from our bank:', e)
    spec = fix(raw) if raw else None
    if spec is None:
        print('using a story from our bank')
        spec = fix(from_bank(prompt))
    return spec
