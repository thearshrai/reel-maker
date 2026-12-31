"""The animal library: how each animal looks as a toy made of soft shapes.
Sizes are in metres for a toy about 1.5 to 2.5 m tall. A missing value takes the plan's default.
Colours: main, belly, legs (lower legs), accent (nose, hooves, tail tip), eye (iris).
pattern: (kind, colour, scale). Kinds: spots, stripes, patches, rosettes, none.
feat: extra parts that grow on (see creature.FEATURES)."""
import copy

QUAD = dict(plan='quad', bl=.95, br=.31, bsq=(.86, 1., 1.), ll=.66, lr=.085, lsp=.55, nl=.50, nr=.15, na=52,
            hl=.44, hr=.145, sn=.55, snr=.72, tl=.45, tr=.035, ta=-58, tuft=False, ears=('pointy', 1.), eye=1.,
            col=dict(main='#c8752e', belly='#f0c79a', legs='#7a4018', accent='#3a2418', eye='#5a2a10'),
            pattern=('none', '#000000', 1.), feat=[], foot='hoof', home='grass')
FISH = dict(plan='fish', fl=1.8, fw=.30, fh=.42, fsn=.5, tailfin=1., dorsal=1., eye=1.,
            col=dict(main='#ff8a1e', belly='#ffe3b0', legs='#ff8a1e', accent='#ffffff', eye='#1a1a1a'),
            pattern=('none', '#000000', 1.), feat=[], home='sea')
BIRD = dict(plan='bird', bw=.34, bh=.48, bt=70, nl=.12, nr=.12, hr=.16, ll=.30, lr=.035, beak=(.16, .05, 'cone'),
            wing=1., tail=.5, eye=1.2,
            col=dict(main='#f3f3f3', belly='#ffffff', legs='#ff9a1e', accent='#ff9a1e', eye='#1a1a1a'),
            pattern=('none', '#000000', 1.), feat=[], home='grass')

A = {}


def q(name, **k):
    A[name] = dict(copy.deepcopy(QUAD), **k)


def f(name, **k):
    A[name] = dict(copy.deepcopy(FISH), **k)


def b(name, **k):
    A[name] = dict(copy.deepcopy(BIRD), **k)


C = lambda main, belly, legs, accent, eye='#3a1a0a': dict(main=main, belly=belly, legs=legs, accent=accent, eye=eye)

# ---- the starting toys ----
q('horse', col=C('#c8752e', '#f0c79a', '#7a4018', '#3a2418'), tuft=True)
q('dog', bl=.70, br=.25, ll=.42, lr=.075, nl=.22, nr=.13, na=40, hl=.40, hr=.15, sn=.45, snr=.62, tl=.38, tr=.04, ta=35,
  ears=('floppy', 1.), foot='paw', col=C('#d99a52', '#f6ddb4', '#c4813f', '#2a1a14'))
q('lizard', bl=1.0, br=.20, bsq=(1., 1., .75), ll=.22, lr=.06, lsp=1.05, nl=.12, nr=.13, na=15, hl=.36, hr=.12, sn=.55, snr=.7,
  tl=1.0, tr=.08, ta=-8, ears=('none', 0), foot='paw', col=C('#58b448', '#d8e88a', '#3f8a35', '#2a4a20', '#d9a11a'), home='desert')
f('goldfish')
b('chicken', col=C('#fff7ea', '#ffffff', '#ffb02e', '#ffb02e'), feat=[('crest', '#e8312e', 1.)])

# ---- big land animals ----
q('giraffe', nl=1.75, nr=.13, na=68, ll=1.05, lr=.07, br=.29, hl=.42, hr=.12, tl=.55, tuft=True, ears=('pointy', .9),
  col=C('#f3dca5', '#f8ead0', '#e8cf9a', '#3a2a22'), pattern=('patches', '#b8581c', 1.), feat=[('ossicones', '#7a4a20', 1.)], home='savanna')
q('elephant', bl=1.05, br=.52, ll=.72, lr=.17, lsp=.58, nl=.10, nr=.33, na=20, hl=.40, hr=.34, sn=.25, snr=.6, tl=.40, tr=.03, tuft=True,
  ears=('round', .5), foot='paw', col=C('#9da3ab', '#b3b8bf', '#8a9098', '#6d737b'), feat=[('trunk', '#9da3ab', 1.), ('big_ears', '#9298a1', 1.3), ('tusks', '#fbf6e6', 1.)], home='savanna')
q('rhino', bl=1.05, br=.42, ll=.45, lr=.15, nl=.10, nr=.28, na=10, hl=.55, hr=.24, sn=.6, snr=.8, tl=.30, ears=('pointy', .8), foot='paw',
  col=C('#8f8a86', '#a39e9a', '#7d7874', '#5d5854'), feat=[('nose_horn', '#d6cbb5', 1.)], home='savanna')
q('hippo', bl=1.0, br=.50, bsq=(.95, 1, .9), ll=.32, lr=.17, nl=.06, nr=.34, na=5, hl=.55, hr=.33, sn=.55, snr=.95, tl=.2, ears=('round', .5), foot='paw',
  col=C('#8a7b8c', '#d8a3a6', '#7a6b7c', '#5a4b5c'), home='river')
q('cow', bl=1.0, br=.38, ll=.55, lr=.10, nl=.25, nr=.20, na=30, hl=.48, hr=.17, sn=.5, snr=.85, tl=.55, tuft=True, ears=('round', .9),
  col=C('#ffffff', '#ffd0d6', '#f2f2f2', '#2a2a2a'), pattern=('blotch', '#1e1e1e', 1.), feat=[('horns', '#efe6cf', .6)], home='farm')
q('pig', bl=.80, br=.36, ll=.30, lr=.09, nl=.10, nr=.24, na=10, hl=.40, hr=.22, sn=.35, snr=.75, tl=.18, ears=('pointy', 1.1), foot='hoof',
  col=C('#ffb3c1', '#ffc9d3', '#ffa6b6', '#e57d92'), feat=[('snout_disc', '#ff9db0', 1.)], home='farm')
q('zebra', col=C('#ffffff', '#ffffff', '#f2f2f2', '#1e1e1e'), pattern=('stripes', '#161616', 1.), tuft=True, feat=[('neck_mane', '#1e1e1e', 1.)], home='savanna')
q('deer', bl=.85, br=.26, ll=.75, lr=.06, nl=.45, nr=.11, na=60, hl=.38, hr=.12, tl=.18, ears=('pointy', 1.3),
  col=C('#b9773c', '#f3e2c7', '#a86a33', '#2a1a14'), pattern=('spots', '#f6ead2', .6), feat=[('antlers', '#d9c3a0', 1.)], home='forest')
q('moose', bl=1.05, br=.36, ll=.85, lr=.09, nl=.30, nr=.18, na=40, hl=.55, hr=.17, sn=.6, snr=.85, tl=.15, ears=('pointy', 1.1),
  col=C('#5a3a24', '#7a5638', '#4a2e1c', '#2a1a10'), feat=[('antlers', '#c8a878', 1.6)], home='forest')
q('camel', bl=1.0, br=.32, ll=.95, lr=.08, nl=.75, nr=.13, na=35, hl=.45, hr=.14, tl=.4, ears=('round', .7), foot='paw',
  col=C('#d4a466', '#e6c08a', '#c89656', '#7a5530'), feat=[('hump', '#c99858', 1.)], home='desert')
q('lion', bl=.85, br=.31, ll=.52, lr=.10, nl=.25, nr=.18, na=40, hl=.42, hr=.21, sn=.35, snr=.7, tl=.70, tr=.04, ta=-30, tuft=True,
  ears=('round', .8), foot='paw', col=C('#dea04e', '#f2d3a0', '#d29445', '#4a2a1a', '#c08a1a'), feat=[('mane', '#8a4a1c', 1.4)], home='savanna')
q('tiger', bl=.95, br=.31, ll=.50, lr=.10, nl=.22, nr=.18, na=35, hl=.40, hr=.21, sn=.35, snr=.7, tl=.85, tr=.045, ta=-25,
  ears=('round', .8), foot='paw', col=C('#f08a2a', '#fff2dc', '#e8812a', '#2a1a14', '#d9a11a'), pattern=('stripes', '#1a1210', 1.), home='jungle')
q('cheetah', bl=.95, br=.25, ll=.62, lr=.07, nl=.25, nr=.13, na=35, hl=.32, hr=.15, sn=.35, snr=.65, tl=.85, tr=.035, ta=-20,
  ears=('round', .7), foot='paw', col=C('#e8b45a', '#fbeccc', '#dcaa52', '#2a1a14', '#d9a11a'), pattern=('spots', '#1e1610', 1.2), home='savanna')
q('leopard', bl=.90, br=.28, ll=.48, lr=.08, nl=.22, nr=.15, na=35, hl=.36, hr=.18, sn=.35, snr=.65, tl=.85, tr=.04, ta=-30,
  ears=('round', .7), foot='paw', col=C('#e3ad55', '#fbeccc', '#d8a24e', '#2a1a14', '#9acb3a'), pattern=('rosettes', '#2a1a10', 1.), home='jungle')
q('wolf', bl=.85, br=.27, ll=.55, lr=.08, nl=.28, nr=.15, na=35, hl=.45, hr=.16, sn=.55, snr=.6, tl=.55, tr=.07, ta=-35, ears=('pointy', 1.2),
  foot='paw', col=C('#8a8f99', '#e2e4e8', '#7a7f89', '#22252b', '#d9a11a'), home='snow')
q('fox', bl=.70, br=.22, ll=.40, lr=.06, nl=.20, nr=.12, na=35, hl=.38, hr=.13, sn=.6, snr=.55, tl=.70, tr=.09, ta=-10, ears=('pointy', 1.5),
  foot='paw', col=C('#f06a1e', '#ffffff', '#3a2a22', '#2a1a14', '#d9a11a'), home='forest')
q('cat', bl=.65, br=.22, ll=.40, lr=.065, nl=.18, nr=.13, na=40, hl=.30, hr=.17, sn=.3, snr=.55, tl=.70, tr=.04, ta=50, ears=('pointy', 1.1),
  foot='paw', col=C('#f2a04a', '#fff1dc', '#e8963f', '#e2607a', '#5da564'), pattern=('stripes', '#c86a1e', .8), home='house')
q('bear', bl=.95, br=.42, ll=.50, lr=.15, nl=.15, nr=.25, na=20, hl=.45, hr=.24, sn=.4, snr=.6, tl=.10, ears=('round', .8), foot='paw',
  col=C('#7a4a26', '#8a5a34', '#6a3e1e', '#2a1a10'), home='forest')
q('polar bear', bl=1.0, br=.42, ll=.50, lr=.15, nl=.25, nr=.24, na=20, hl=.48, hr=.22, sn=.45, snr=.6, tl=.10, ears=('round', .7), foot='paw',
  col=C('#f6f3ea', '#ffffff', '#ece8dc', '#1e1e1e'), home='snow')
q('panda', bl=.90, br=.42, ll=.42, lr=.15, nl=.12, nr=.26, na=20, hl=.40, hr=.27, sn=.3, snr=.55, tl=.08, ears=('round', .9), foot='paw',
  col=C('#ffffff', '#ffffff', '#1e1e1e', '#1e1e1e'), feat=[('eye_patches', '#1e1e1e', 1.)], home='forest')
q('kangaroo', bl=.70, br=.32, ll=.55, lr=.12, lsp=.7, nl=.25, nr=.15, na=70, hl=.40, hr=.15, sn=.5, snr=.6, tl=1.0, tr=.12, ta=-35, ears=('pointy', 1.5),
  foot='paw', col=C('#c2814a', '#ead0b0', '#b07240', '#2a1a14'), home='desert')
q('rabbit', bl=.55, br=.25, ll=.25, lr=.08, nl=.10, nr=.15, na=40, hl=.30, hr=.18, sn=.25, snr=.6, tl=.10, tr=.08, ears=('long', 1.6), foot='paw',
  col=C('#e9e0d4', '#ffffff', '#ddd2c4', '#ff9fb0'), home='grass')
q('mouse', bl=.45, br=.18, ll=.15, lr=.05, nl=.08, nr=.12, na=20, hl=.30, hr=.13, sn=.6, snr=.5, tl=.70, tr=.025, ta=-5, ears=('round', 1.6), foot='paw',
  col=C('#a8a8b0', '#e8e8ee', '#ff9fb0', '#ff9fb0'), home='house')
q('sloth', bl=.70, br=.30, ll=.45, lr=.07, nl=.12, nr=.18, na=30, hl=.30, hr=.18, sn=.25, snr=.6, tl=.05, ears=('none', 0), foot='paw',
  col=C('#a88a6a', '#c8ab8a', '#98795a', '#3a2a1a'), feat=[('eye_patches', '#5a4028', 1.)], home='jungle')
q('crocodile', bl=1.2, br=.26, bsq=(1.1, 1., .7), ll=.20, lr=.07, lsp=1.05, nl=.10, nr=.20, na=5, hl=.75, hr=.17, sn=.75, snr=.75,
  tl=1.4, tr=.12, ta=-6, ears=('none', 0), foot='paw', col=C('#4f8a3a', '#d8d79a', '#3f7a30', '#2a4a20', '#d9c11a'), pattern=('spots', '#2f5a24', 1.8),
  feat=[('spikes', '#3a6a2c', 1.)], home='river')
q('turtle', bl=.70, br=.22, bsq=(1.1, 1, .7), ll=.20, lr=.08, lsp=1.2, nl=.25, nr=.08, na=20, hl=.22, hr=.09, sn=.3, snr=.7, tl=.15, tr=.04,
  ears=('none', 0), foot='paw', col=C('#8fbf5a', '#e8e0a0', '#7aaa4a', '#4a6a2a'), feat=[('shell', '#6a8a3a', 1.)], home='river')
q('snake', bl=1.7, br=.14, bsq=(1, 1, 1), ll=.0, lr=.001, nl=.15, nr=.12, na=40, hl=.30, hr=.12, sn=.5, snr=.75, tl=1.2, tr=.08, ta=-2,
  ears=('none', 0), foot='none', col=C('#6aaa3a', '#e8e48a', '#6aaa3a', '#3a5a20', '#d9c11a'), pattern=('stripes', '#2f5a24', 2.), home='jungle')
q('dinosaur', bl=1.1, br=.40, ll=.75, lr=.13, nl=.55, nr=.17, na=45, hl=.55, hr=.22, sn=.5, snr=.8, tl=1.2, tr=.13, ta=-15, ears=('none', 0), foot='paw',
  col=C('#6a9a4a', '#d8d79a', '#5a8a3a', '#2a3a1a', '#d9a11a'), feat=[('spikes', '#c8562a', 1.)], home='jungle')

# ---- sea ----
f('shark', fl=2.4, fw=.34, fh=.46, col=C('#7f93a6', '#f2f4f6', '#7f93a6', '#ffffff', '#111111'), dorsal=1.8, tailfin=1.6, feat=[('teeth', '#ffffff', 1.)])
f('orca', fl=2.5, fw=.44, fh=.55, col=C('#1c1d22', '#ffffff', '#1c1d22', '#ffffff', '#111111'), dorsal=2.2, tailfin=1.5, feat=[('eye_patches', '#ffffff', 1.)])
f('dolphin', fl=2.1, fw=.32, fh=.38, fsn=.8, col=C('#7d92a8', '#e8eef2', '#7d92a8', '#ffffff', '#111111'), dorsal=1.3, tailfin=1.3)
f('whale', fl=3.0, fw=.62, fh=.62, col=C('#4a5f7a', '#c8d2dc', '#4a5f7a', '#ffffff', '#111111'), dorsal=.5, tailfin=2.0)
f('clownfish', fl=1.3, fw=.25, fh=.50, col=C('#ff7a1a', '#ff9a3a', '#ff7a1a', '#ffffff', '#111111'), pattern=('bands', '#ffffff', 1.))
f('eel', fl=3.0, fw=.16, fh=.20, col=C('#5a6a3a', '#a8b07a', '#5a6a3a', '#ffffff', '#e8c11a'), dorsal=.4, tailfin=.4)
f('anglerfish', fl=1.5, fw=.42, fh=.60, col=C('#3a3040', '#5a4a5a', '#3a3040', '#ffffff', '#e8e81a'), feat=[('lure', '#ffe85a', 1.), ('teeth', '#ffffff', 1.)])
f('pufferfish', fl=1.2, fw=.50, fh=.55, col=C('#e8c86a', '#fff6dc', '#e8c86a', '#ffffff', '#111111'), pattern=('spots', '#6a5020', .8), feat=[('spines', '#fff1c8', 1.)])

# ---- birds ----
b('penguin', bw=.36, bh=.58, bt=85, nl=.05, hr=.17, ll=.12, lr=.05, beak=(.13, .05, 'cone'), wing=.8, tail=.2,
  col=C('#1e2230', '#ffffff', '#ff9a1e', '#ff9a1e', '#111111'), home='snow')
b('owl', eyes='front', bw=.40, bh=.52, bt=80, nl=.02, hr=.24, ll=.12, lr=.045, beak=(.07, .05, 'hook'), wing=1., tail=.3, eye=1.7,
  col=C('#a8784a', '#e8d2b0', '#d8b27a', '#3a2a1a', '#f2a51a'), pattern=('spots', '#6a4a2a', 1.5), home='forest')
b('flamingo', bw=.30, bh=.30, bt=15, nl=.70, nr=.05, hr=.11, ll=1.0, lr=.03, beak=(.18, .045, 'bent'), wing=.9, tail=.4,
  col=C('#ff8fb0', '#ffb3c8', '#ff7aa0', '#1e1e1e', '#f2c31a'), home='river')
b('eagle', bw=.34, bh=.48, bt=55, nl=.12, hr=.15, ll=.25, lr=.04, beak=(.14, .06, 'hook'), wing=1.6, tail=.6,
  col=C('#5a3a20', '#6a4a2a', '#ffcf3a', '#ffcf3a', '#f2a51a'), feat=[('white_head', '#ffffff', 1.)], home='mountain')
b('parrot', bw=.28, bh=.42, bt=60, nl=.08, hr=.16, ll=.15, lr=.035, beak=(.12, .07, 'hook'), wing=1., tail=1.2,
  col=C('#2ec24a', '#ffd62e', '#7a7a7a', '#ff4a2a', '#1a1a1a'), home='jungle')
b('duck', bw=.32, bh=.34, bt=25, nl=.22, nr=.08, hr=.14, ll=.15, lr=.035, beak=(.16, .06, 'flat'), wing=1., tail=.4,
  col=C('#fff2c8', '#ffffff', '#ff9a1e', '#ff9a1e', '#111111'), home='river')
b('ostrich', bw=.42, bh=.48, bt=25, nl=1.0, nr=.06, hr=.11, ll=1.1, lr=.06, beak=(.12, .05, 'flat'), wing=.9, tail=.6,
  col=C('#2a2420', '#f2efe8', '#e8b8a0', '#e8b8a0', '#111111'), home='savanna')
b('peacock', bw=.30, bh=.40, bt=40, nl=.30, nr=.07, hr=.12, ll=.35, lr=.035, beak=(.09, .035, 'cone'), wing=.9, tail=2.4,
  col=C('#1a5ad8', '#2a7ae8', '#9a8a7a', '#9a8a7a', '#111111'), feat=[('crest', '#1a5ad8', 1.)], home='forest')
b('bat', bw=.22, bh=.30, bt=70, nl=.02, hr=.15, ll=.08, lr=.02, beak=(.04, .04, 'cone'), wing=2.2, tail=.05,
  col=C('#3a3038', '#4a4048', '#3a3038', '#2a2028', '#e8c11a'), feat=[('bat_ears', '#3a3038', 1.)], home='night')

ALIASES = {'elephants': 'elephant', 'giraffes': 'giraffe', 'shark': 'shark', 'great white': 'shark', 'great white shark': 'shark',
           'killer whale': 'orca', 'blue whale': 'whale', 'humpback': 'whale', 'alligator': 'crocodile', 'croc': 'crocodile',
           'gator': 'crocodile', 'puppy': 'dog', 'kitten': 'cat', 'tortoise': 'turtle', 'python': 'snake', 'cobra': 'snake',
           'viper': 'snake', 'grizzly': 'bear', 'brown bear': 'bear', 'koala': 'bear', 'hare': 'rabbit', 'bunny': 'rabbit',
           'rat': 'mouse', 'hamster': 'mouse', 'reindeer': 'deer', 'elk': 'moose', 'puma': 'leopard', 'jaguar': 'leopard',
           'cougar': 'leopard', 'panther': 'leopard', 'lioness': 'lion', 'pony': 'horse', 'donkey': 'horse', 'zebras': 'zebra',
           'goat': 'deer', 'sheep': 'cow', 'bull': 'cow', 'ox': 'cow', 'buffalo': 'cow', 'bison': 'cow', 'boar': 'pig',
           'warthog': 'pig', 'gecko': 'lizard', 'iguana': 'lizard', 'chameleon': 'lizard', 'komodo dragon': 'crocodile',
           't rex': 'dinosaur', 't-rex': 'dinosaur', 'trex': 'dinosaur', 'fish': 'goldfish', 'nemo': 'clownfish',
           'puffer fish': 'pufferfish', 'blowfish': 'pufferfish', 'angler fish': 'anglerfish', 'emperor penguin': 'penguin',
           'hen': 'chicken', 'rooster': 'chicken', 'swan': 'duck', 'goose': 'duck', 'hawk': 'eagle', 'falcon': 'eagle',
           'vulture': 'eagle', 'macaw': 'parrot', 'emu': 'ostrich', 'dolphins': 'dolphin', 'sea turtle': 'turtle'}

STARTS = {'quad': ['horse', 'dog', 'lizard'], 'fish': ['goldfish'], 'bird': ['chicken']}
PREDATORS = {'lion': 'lion', 'tiger': 'tiger', 'wolf': 'wolf', 'crocodile': 'crocodile', 'bear': 'bear', 'shark': 'shark',
             'orca': 'orca', 'eagle': 'eagle', 'snake': 'snake', 'leopard': 'leopard', 'fox': 'fox'}


def find(name):
    n = (name or '').lower().strip().replace('_', ' ')
    for w in ('the ', 'a ', 'an '):
        if n.startswith(w):
            n = n[len(w):]
    if n in A:
        return n
    if n in ALIASES:
        return ALIASES[n]
    if n.endswith('s') and n[:-1] in A:
        return n[:-1]
    for k in sorted(A, key=len, reverse=True):
        if k in n:
            return k
    for k, v in ALIASES.items():
        if k in n:
            return v
    return None


def get(name):
    return copy.deepcopy(A[name])


def start_for(target):
    """the plain toy the story starts from"""
    p = A[target]['plan']
    if p == 'quad':
        t = A[target]
        if t['ll'] < .3 and t['bl'] > .9:
            return 'lizard' if target != 'lizard' else 'dog'
        if t['bl'] < .75:
            return 'dog' if target != 'dog' else 'horse'
        return 'horse' if target != 'horse' else 'dog'
    return STARTS[p][0] if STARTS[p][0] != target else STARTS[p][-1]
