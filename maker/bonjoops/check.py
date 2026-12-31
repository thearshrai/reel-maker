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
    dict(word='dessert', word_en='dessert', trap='désert', trap_en='desert', emoji_word='\U0001f370', emoji_trap='\U0001f3dc\ufe0f',
         scene='dining', other='PAPA', hook='One letter between cake and the Sahara', keys=['cake', 'sahara', 'sand'],
         max_fr="On mange le désert ?", max_en="Shall we eat the desert?",
         other_fr="Le désert ? Tu veux manger du sable ?", other_en="The desert? You want to eat sand?",
         punch="He wanted cake. He got the Sahara.", question="Dessert or désert: which one has sand?"),
    dict(word='pain', word_en='bread', trap='bain', trap_en='bath', emoji_word='\U0001f956', emoji_trap='\U0001f6c1',
         scene='street', other='MADAME', hook='One letter turned his bread into a bath', keys=['bakery', 'baguette', 'boulangerie'],
         max_fr="Un bain, s'il vous plaît !", max_en="A bath, please!",
         other_fr="Un bain ? Ici, c'est une boulangerie !", other_en="A bath? This is a bakery!",
         punch="He wanted a baguette. He asked for a bath.", question="Pain or bain: which one can you eat?"),
    dict(word='mer', word_en='sea', trap='mère', trap_en='mother', emoji_word='\U0001f30a', emoji_trap='\U0001f469',
         scene='entry', other='PAPA', hook='In French, the sea and your mom sound the same', keys=['mom', 'mum', 'beach', 'ocean', 'maman'],
         max_fr="Je veux voir la mer !", max_en="I want to see the sea!",
         other_fr="Ta mère ? Elle est dans la cuisine !", other_en="Your mom? She's in the kitchen!",
         punch="He wanted the beach. He got his mom.", question="Mer or mère: which one has fish?"),
    dict(word='bibliothèque', word_en='library', trap='librairie', trap_en='bookshop', emoji_word='\U0001f4da', emoji_trap='\U0001f4b6',
         scene='street', other='MADAME', hook='Free books in France? Not at the librairie', keys=['book', 'books', 'library', 'livre'],
         max_fr="C'est la librairie ? Je prends dix livres !", max_en="Is this the bookshop? I'll take ten books!",
         other_fr="Dix livres ? Ça fait cent cinquante euros !", other_en="Ten books? That's 150 euros!",
         punch="He thought the books were free. They were not.", question="Bibliothèque or librairie: where are books free?"),
    dict(word='endroit', word_en='place', trap='location', trap_en='rent', emoji_word='\U0001f4cd', emoji_trap='\U0001f3e0',
         scene='door', other='MADAME', hook='Never ask for the location in France', keys=['location', 'rent', 'apartment', 'house'],
         max_fr="C'est quoi, la location ?", max_en="What's the rent?",
         other_fr="La location ? Neuf cents euros par mois !", other_en="The rent? 900 euros a month!",
         punch="He wanted directions. He got a lease.", question="Location in French: a place or rent?"),
    dict(word='à vos souhaits', word_en='bless you', trap='je vous blesse', trap_en='I hurt you', emoji_word='\U0001f927', emoji_trap='\U0001f915',
         scene='street', other='MADAME', hook='Saying bless you in French be like', keys=['bless', 'sneeze', 'blesser', 'atchoum'],
         max_fr="Je vous blesse !", max_en="I hurt you!",
         other_fr="Vous me blessez ? Au secours !", other_en="You're hurting me? Help!",
         punch="She sneezed. He confessed to a crime.", question="How do you say bless you in French?"),
    dict(word='voiture', word_en='car', trap='car', trap_en='bus', emoji_word='\U0001f697', emoji_trap='\U0001f68c',
         scene='street', other='PAPA', hook='Your car in France is... a bus?', keys=['car', 'bus', 'drive'],
         max_fr="Regarde mon car !", max_en="Look at my coach!",
         other_fr="Ton car ? Tu conduis un bus ?", other_en="Your coach? You drive a bus?",
         punch="He bought a car. In French, he bought a bus.", question="Voiture or car: which one is yours?"),
    dict(word='pain au chocolat', word_en='chocolate pastry', trap='chocolatine', trap_en='the same pastry', emoji_word='\U0001f950', emoji_trap='\U0001f36b',
         scene='street', other='MADAME', hook='This word splits France in two', keys=['croissant', 'pastry', 'chocolate', 'chocolatine'],
         max_fr="Un pain au chocolat, s'il vous plaît !", max_en="A chocolate bread, please!",
         other_fr="Ici, on dit chocolatine !", other_en="Here, we say chocolatine!",
         punch="Same pastry. Two names. One war.", question="Pain au chocolat or chocolatine: which team are you?"),
    dict(word="j'ai chaud", word_en="I'm hot", trap='je suis chaud', trap_en="I'm up for it", emoji_word='\U0001f975', emoji_trap='\U0001f4aa',
         scene='street', other='PAPA', hook="Saying I'm hot in French be like", keys=['hot', 'chaud', 'summer', 'heat'],
         max_fr="Je suis chaud !", max_en="I'm up for it!",
         other_fr="Super ! On court dix kilomètres !", other_en="Great! We're running ten kilometers!",
         punch="He wanted a fan. He got a marathon.", question="J'ai chaud or je suis chaud: which one means you're hot?"),
    dict(word="je t'aime", word_en='I love you', trap="je t'aime bien", trap_en='I like you... a bit', emoji_word='\u2764\ufe0f', emoji_trap='\U0001f642',
         scene='entry', other='PAPA', hook='Adding one word to I love you in French', keys=['love', 'aime', 'dad', 'papa'],
         max_fr="Je t'aime bien, Papa !", max_en="I like you, Dad!",
         other_fr="Bien ? Seulement bien ?!", other_en="Like? Only like?!",
         punch="One word. Dad is still upset.", question="Je t'aime or je t'aime bien: which one do you say to Mom?"),
]
KEYS = {'avocat': ['lawyer', 'avocado', 'guacamole'], 'poisson': ['fish', 'poison', 'restaurant'], 'cheveux': ['hair', 'horse', 'grandma'],
        'glace': ['ice cream', 'mirror'], 'pêche': ['peach', 'fishing'], 'vol': ['flight', 'plane', 'airport', 'theft'],
        "l'addition": ['bill', 'check', 'pay', 'math']}
for b in BANK:
    b.setdefault('keys', KEYS.get(b['word'], []))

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


def from_bank(prompt, used=()):
    """the story the prompt asks for (a French word, its meaning or a topic); else one not made yet"""
    p = ' ' + re.sub(r"[^a-z0-9' ]+", ' ', plain(prompt)) + ' '
    best, score = None, 0
    for b in BANK:
        words = [b['word'], b['trap'], b['word_en'], b['trap_en']] + b.get('keys', [])
        sc = max((len(w) for w in (plain(x).strip() for x in words) if len(w) > 2 and re.search(r"[ ']" + re.escape(w) + r"s? ", p)), default=0)
        if sc > score:
            best, score = b, sc
    if best:
        return dict(best)
    left = [b for b in BANK if b['word'] not in used] or BANK
    return dict(random.choice(left))


def write(prompt, use_ai=False, used=()):
    """our checked stories first; the free AI only when asked to (use_ai) and no story fits"""
    p = (prompt or '').lower()
    b = from_bank(prompt, used)
    hit = any(plain(w) in plain(p) for w in [b['word'], b['trap'], b['word_en'], b['trap_en']] + b.get('keys', []))
    raw = None
    if use_ai and not hit and not re.fullmatch(r'\s*(surprise me|random|anything)?\s*', p):
        from brain import ask
        import json
        ex = '\n'.join(json.dumps({k: v for k, v in x.items() if k != 'keys'}, ensure_ascii=False) for x in BANK[:3])
        user = (f'Request from the page owner: "{prompt}"\nWrite one story as JSON. If the request names a French word, use it. '
                f'If it names a situation, find a good French word with two meanings for it.')
        try:
            raw = ask(SYSTEM + ex, user, schema(), .7)
        except Exception as e:
            print('script writer failed, using a story from our bank:', e)
    spec = fix(raw) if raw else None
    if spec is None:
        spec = fix(b)
        spec['matched'] = hit
    return spec
