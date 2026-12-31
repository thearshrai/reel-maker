"""Zoo Body: ask the free AI for a script, then check and fix it so the 3D maker can always draw it.
If the AI fails, a plain script is made from the animal library, so a reel still comes out."""
import json, re, random
from . import animals as A
from .creature import feature_meshes

ACTS = ['change', 'grow', 'paint', 'faint', 'swell', 'freeze', 'overheat', 'fall', 'sink', 'stuck', 'confused', 'danger', 'defend', 'reveal', 'xray', 'fact']
PARTS = ['', 'neck', 'legs', 'tail', 'nose', 'head', 'body', 'ears']
PART_MAP = {'neck': 'neck', 'legs': 'legs', 'leg': 'legs', 'feet': 'legs', 'tail': 'tail', 'nose': 'snout', 'snout': 'snout', 'trunk': 'snout',
            'face': 'snout', 'mouth': 'snout', 'jaw': 'snout', 'beak': 'head', 'head': 'head', 'ears': 'head', 'eyes': 'head',
            'body': 'body', 'belly': 'body', 'fat': 'body', 'skin': 'body', 'fins': 'body', 'wings': 'body', '': ''}
ACT_MAP = {'stretch': 'change', 'shrink': 'change', 'longer': 'change', 'bigger': 'change', 'add': 'grow', 'give': 'grow', 'attach': 'grow',
           'faints': 'faint', 'passes out': 'faint', 'falls': 'fall', 'trip': 'fall', 'swells': 'swell', 'explode': 'swell', 'cold': 'freeze',
           'freezes': 'freeze', 'hot': 'overheat', 'burn': 'overheat', 'drown': 'sink', 'sinks': 'sink', 'attack': 'danger', 'predator': 'danger',
           'kick': 'defend', 'fight': 'defend', 'escape': 'defend', 'built': 'reveal', 'name': 'reveal', 'x-ray': 'xray', 'inside': 'xray',
           'colour': 'paint', 'color': 'paint', 'spots': 'paint', 'stripes': 'paint'}
FEAT_WORDS = {'horn': 'horns', 'horns': 'horns', 'antler': 'antlers', 'antlers': 'antlers', 'tusk': 'tusks', 'tusks': 'tusks', 'trunk': 'trunk',
              'ears': 'big_ears', 'ear': 'big_ears', 'big ears': 'big_ears', 'mane': 'mane', 'hair': 'mane', 'hump': 'hump', 'shell': 'shell',
              'spike': 'spikes', 'spikes': 'spikes', 'armor': 'spikes', 'armour': 'spikes', 'plates': 'spikes', 'wings': 'wings', 'wing': 'wings',
              'teeth': 'teeth', 'fangs': 'teeth', 'light': 'lure', 'lure': 'lure', 'lamp': 'lure', 'spines': 'spines', 'crest': 'crest',
              'ossicones': 'ossicones', 'knobs': 'ossicones', 'disc': 'snout_disc', 'patches': 'eye_patches', 'mask': 'eye_patches',
              'heart': 'heart', 'lungs': 'heart', 'stomach': 'heart', 'blood': 'heart', 'muscle': 'heart', 'brain': 'heart'}
PREDS = list(A.PREDATORS)
ORGANS = ('heart', 'lungs', 'stomach', 'blood', 'muscle', 'brain')

SYSTEM = """You write scripts for "Zoo Body", an Instagram page of short 3D cartoon reels (about 25 seconds).
FORMAT: you BUILD an animal from a plain toy, one fix at a time. Every fix causes a NEW problem. Only at the end you say its name.
The viewer guesses along. The last line is always: "Did God really make this? Or is this just evolution?" (it is added for you, do NOT write it).

RULES
- Beat 1 breaks the toy in the first second: something big, bright and strange happens (stretch, swell, it faints...).
- Then alternate: problem -> silly fix you can SEE -> new problem -> fix ...
- Every problem and fix must be a REAL fact about how the animal's body works, said in kid-simple words.
- Lines are short: 3 to 10 words. Spoken English. Use "you" ("So you give it a giant heart.").
- Drama on problems: end them with "!" ("It faints!", "Its head floods!").
- Do NOT say the animal's name before the "reveal" beat.
- Use 7 or 8 beats. One "reveal" beat near the end: "You just built a NAME!". You may add one last surprising fact after it.
- No "send this to", no "tag a friend". Clean for all ages.
- "big" is 1 to 3 words shown huge on screen (like "6 FT NECK", "NO BLOOD!", "GIANT HEART", "BAM!").

ACTS (what the 3D animal does):
change = a body part changes size (part: neck, legs, tail, nose, head, body, ears)
grow = a new thing grows on (thing: one of the animal's parts listed below, or "heart" for any inside organ)
paint = its colours and pattern appear
faint, swell (part), freeze, overheat, fall, sink, stuck, confused = problems
danger = a hunter comes (thing: one hunter from the list) ; defend = how it fights back (thing: kick, bite, run, hide...)
reveal = you say its name ; xray = see inside for a fact ; fact = a surprising number or fact

EXAMPLE for a giraffe (start toy: horse):
{"name":"giraffe","title":"How a giraffe is built","beats":[
{"say":"You stretch a horse's neck. Six feet!","act":"change","part":"neck","thing":"","big":"6 FT NECK"},
{"say":"It faints! No blood up there.","act":"faint","part":"","thing":"","big":"NO BLOOD!"},
{"say":"So you give it a giant heart.","act":"grow","part":"","thing":"heart","big":"GIANT HEART"},
{"say":"But when it drinks, its head floods!","act":"swell","part":"head","thing":"","big":"TOO MUCH!"},
{"say":"So you add tiny valves. Like doors.","act":"grow","part":"","thing":"ossicones","big":"VALVES"},
{"say":"Then a lion comes!","act":"danger","part":"","thing":"lion","big":"LION!"},
{"say":"So, a kick. That kills lions!","act":"defend","part":"","thing":"kick","big":"BAM!"},
{"say":"You just built a giraffe!","act":"reveal","part":"","thing":"","big":""}],
"caption":"Every fix made a new problem.\\nGod or evolution? Comment ONE word.","comment":"Both answers welcome. Keep it kind. Which animal should we build next?"}"""


def schema(names):
    return {"type": "object", "properties": {
        "name": {"type": "string"}, "looks_like": {"type": "string", "enum": names}, "title": {"type": "string"},
        "beats": {"type": "array", "minItems": 6, "maxItems": 9, "items": {"type": "object", "properties": {
            "say": {"type": "string"}, "act": {"type": "string", "enum": ACTS}, "part": {"type": "string", "enum": PARTS},
            "thing": {"type": "string"}, "big": {"type": "string"}}, "required": ["say", "act", "part", "thing", "big"]}},
        "caption": {"type": "string"}, "comment": {"type": "string"}},
        "required": ["name", "looks_like", "title", "beats", "caption", "comment"]}


def user_msg(prompt, animal, start, feats):
    who = f'The animal is: {animal}.' if animal else 'Pick the animal the request is about. If it is not in the list, pick the closest look in looks_like but keep its real name in name.'
    fl = ', '.join(sorted(set(f.replace('_', ' ') for f in feats))) or 'none'
    return (f'Request from the page owner: "{prompt}"\n{who}\nStart toy: {start}.\n'
            f'Parts this animal can grow on (for "grow"): {fl}, heart.\nHunters you may use: {", ".join(PREDS)}.\n'
            'Write the JSON now.')


def an(w):
    return 'an' if w[:1].lower() in 'aeiou' else 'a'


def clean_text(s, n=90):
    s = re.sub(r'[\U00010000-\U0010ffff]', '', str(s or ''))
    s = re.sub(r'\s+', ' ', s.replace('"', '').replace('*', '')).strip()
    return s[:n]


def fallback(animal, start, name=None):
    """a plain script from the library when the AI can't help"""
    t = A.get(animal)
    s = A.get(start)
    nm = name or animal
    beats = []
    if t['plan'] == 'quad':
        diffs = [(abs(t['nl'] - s['nl']), 'neck', 'You stretch its neck. Way up!', 'LONG NECK'),
                 (abs(t['ll'] - s['ll']), 'legs', 'You change its legs!', 'NEW LEGS'),
                 (abs(t['tl'] - s['tl']), 'tail', 'You change its tail!', 'NEW TAIL'),
                 (abs(t['br'] - s['br']), 'body', 'You make it bigger. Much bigger!', 'BIG BODY')]
        diffs.sort(reverse=True)
        d = diffs[0]
        beats.append(dict(say=d[2], act='change', part=d[1], thing='', big=d[3]))
        beats.append(dict(say='It falls over!', act='faint', part='', thing='', big='OOPS!'))
        beats.append(dict(say='So you give it a stronger heart.', act='grow', part='', thing='heart', big='BIG HEART'))
        d = diffs[1]
        beats.append(dict(say=d[2], act='change', part=d[1], thing='', big=d[3]))
    elif t['plan'] == 'fish':
        beats.append(dict(say=f'You stretch a {start}. Way longer!', act='change', part='body', thing='', big='STRETCH!'))
        beats.append(dict(say='It sinks like a rock!', act='sink', part='', thing='', big='IT SINKS!'))
        beats.append(dict(say='So you give it a bigger tail.', act='change', part='tail', thing='', big='BIG TAIL'))
        beats.append(dict(say='Now it gets too cold!', act='freeze', part='', thing='', big='TOO COLD!'))
        beats.append(dict(say='So you give it a stronger heart.', act='grow', part='', thing='heart', big='BIG HEART'))
    else:
        beats.append(dict(say=f'You squeeze a {start}. Hard!', act='swell', part='body', thing='', big='SQUEEZE!'))
        beats.append(dict(say='So you stretch its body.', act='change', part='body', thing='', big='STRETCH'))
        beats.append(dict(say='It falls over!', act='fall', part='', thing='', big='OOPS!'))
        beats.append(dict(say='So you change its legs.', act='change', part='legs', thing='', big='NEW LEGS'))
        beats.append(dict(say='Now it gets too cold!', act='freeze', part='', thing='', big='TOO COLD!'))
        beats.append(dict(say='So you give it a stronger heart.', act='grow', part='', thing='heart', big='BIG HEART'))
    for kind, col, size in t.get('feat', [])[:2]:
        beats.append(dict(say=f'So you give it {kind.replace("_", " ")}.', act='grow', part='', thing=kind, big=kind.replace('_', ' ').upper()))
    pred = 'shark' if t['plan'] == 'fish' else 'eagle' if t['plan'] == 'bird' else 'lion'
    if animal == pred:
        pred = 'orca' if pred == 'shark' else 'wolf'
    if True:
        beats.append(dict(say=f'Then {an(pred)} {pred} comes!', act='danger', part='', thing=pred, big=pred.upper() + '!'))
        beats.append(dict(say='So it fights back. Bam!', act='defend', part='', thing='kick', big='BAM!'))
    beats.append(dict(say=f'You just built {an(nm)} {nm}!', act='reveal', part='', thing='', big=''))
    return dict(name=nm, looks_like=animal, title=f'How a {nm} is built', beats=beats,
                caption='Every fix made a new problem.\nGod or evolution? Comment ONE word.',
                comment='Both answers welcome. Keep it kind. Which animal should we build next?')


def fix(raw, animal, start, feats, need=4):
    name = clean_text(raw.get('name') or animal, 30) or animal
    name = name if name[:1].isupper() else name.lower()
    beats = []
    t = A.get(animal)
    for b in raw.get('beats', [])[:10]:
        say = clean_text(b.get('say'), 110)
        if not say:
            continue
        act = str(b.get('act', '')).lower().strip()
        act = act if act in ACTS else ACT_MAP.get(act, 'fact')
        part = PART_MAP.get(str(b.get('part', '')).lower().strip(), '')
        thing = str(b.get('thing', '')).lower().strip().replace(' ', '_')
        big = clean_text(b.get('big'), 22).upper()
        if act == 'end' or 'evolution' in say.lower():
            continue
        if act == 'change' and not part:
            for w, p in PART_MAP.items():
                if w and re.search(r'\b' + w + r'\b', say.lower()):
                    part = p
                    break
            part = part or 'neck'
        if act == 'swell' and not part:
            part = 'head'
        if act == 'grow':
            th = thing.replace('_', ' ')
            if thing not in feats:
                th2 = FEAT_WORDS.get(th) or next((v for k, v in FEAT_WORDS.items() if k in th or k in say.lower()), None)
                thing = th2 if (th2 in feats or th2 == 'heart') else ('heart' if any(o in say.lower() for o in ORGANS) else (feats[0] if feats else 'heart'))
        if act == 'danger':
            thing = thing if thing in A.PREDATORS else next((p for p in PREDS if p in say.lower()), 'lion' if t['plan'] == 'quad' else 'shark' if t['plan'] == 'fish' else 'eagle')
            if thing == animal:
                thing = 'wolf' if animal != 'wolf' else 'bear'
        beats.append(dict(say=say, act=act, part=part, thing=thing, big=big))
    # name only at the reveal
    ri = next((i for i, b in enumerate(beats) if b['act'] == 'reveal'), None)
    if ri is None:
        beats = [b for b in beats if True][:8]
        ins = len(beats) - (1 if beats and beats[-1]['act'] in ('fact', 'xray') else 0)
        beats.insert(ins, dict(say=f'You just built {an(name)} {name}!', act='reveal', part='', thing='', big=''))
        ri = ins
    for i, b in enumerate(beats):
        if i < ri:
            for nm in {name, animal}:
                if nm and re.search(r'\b' + re.escape(nm) + r's?\b', b['say'], re.I):
                    b['say'] = re.sub(r'\b' + re.escape(nm) + r's?\b', 'it', b['say'], flags=re.I)
    beats = beats[:ri + 2]
    if beats and beats[0]['act'] in ('reveal', 'fact', 'xray', 'defend'):
        beats = beats[1:]
    if beats and beats[0]['act'] in ('danger',):
        beats.insert(0, fallback(animal, start, name)['beats'][0])
    # make sure a "defend" follows a "danger"
    for i, b in enumerate(beats):
        if b['act'] == 'danger' and not any(x['act'] == 'defend' for x in beats[i + 1:i + 3]):
            beats.insert(i + 1, dict(say='So it fights back. Bam!', act='defend', part='', thing='kick', big='BAM!'))
            break
    for b in beats:
        if not b['big']:
            b['big'] = {'faint': 'IT FAINTS!', 'freeze': 'TOO COLD!', 'overheat': 'TOO HOT!', 'swell': 'TOO MUCH!', 'fall': 'OOPS!',
                        'sink': 'IT SINKS!', 'stuck': 'STUCK!', 'confused': '?!', 'defend': 'BAM!',
                        'change': (b['part'] or '').upper().replace('SNOUT', 'NOSE'), 'grow': b['thing'].replace('_', ' ').upper()}.get(b['act'], '')
    if len([b for b in beats if b['act'] != 'reveal']) < need:
        return None
    cap = clean_text(raw.get('caption'), 200) or 'Every fix made a new problem.\nGod or evolution? Comment ONE word.'
    if re.search(r'send this|tag ', cap, re.I):
        cap = 'Every fix made a new problem.\nGod or evolution? Comment ONE word.'
    if 'comment one word' not in cap.lower():
        cap = cap.rstrip('.') + '.\nGod or evolution? Comment ONE word.'
    com = clean_text(raw.get('comment'), 200) or 'Both answers welcome. Keep it kind. Which animal should we build next?'
    if re.search(r'send this|tag ', com, re.I):
        com = 'Both answers welcome. Keep it kind. Which animal should we build next?'
    return dict(name=name, title=clean_text(raw.get('title'), 60) or f'How a {name} is built', beats=beats, caption=cap, comment=com)


SURPRISE = ('surprise', 'random', 'any animal', 'anything', 'you pick', 'your pick', 'idk')


class NoAnimal(Exception):
    pass


def pick_animal(prompt, used=()):
    """the animal the prompt asks for; "surprise me" or an empty prompt picks one not made yet"""
    animal = A.find(prompt)
    if animal:
        return animal
    p = (prompt or '').lower().strip()
    if not p or any(w in p for w in SURPRISE):
        from .bank import S
        left = [a for a in S if a not in used] or list(S)
        return random.choice(left)
    raise NoAnimal(prompt)


def write(prompt, use_ai=False, used=()):
    """returns the checked spec for make.py. Our checked script for the animal is used first;
    the free AI only writes when asked to (use_ai) and the animal has no checked script."""
    from .bank import get as bank_get
    animal = pick_animal(prompt, used)
    start = A.start_for(animal)
    feats = [f[0] for f in A.A[animal].get('feat', [])]
    spec = None
    raw = bank_get(animal)
    if raw:
        spec = fix(dict(raw, title=f"How {an(raw['name'])} {raw['name']} is built"), animal, start, feats, 1)
    if spec is None and use_ai:
        from brain import ask
        try:
            raw = ask(SYSTEM, user_msg(prompt, animal, start, feats), schema(sorted(A.A)))
            spec = fix(raw, animal, start, feats)
        except Exception as e:
            print('script writer failed, using the plain script:', e)
    if spec is None:
        print('using the plain script for', animal)
        spec = fix(fallback(animal, start), animal, start, feats, 1)
    pred = next((b['thing'] for b in spec['beats'] if b['act'] == 'danger'), None)
    spec.update(animal=animal, start=start, predator=pred or '')
    return spec
