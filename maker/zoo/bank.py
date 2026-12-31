"""Zoo Body: our own checked scripts, one for every animal the 3D maker can draw.
The free AI on GitHub wrote nonsense ("add a trunk to its legs"), so these are used instead.
Each beat: (what the voice says, what the animal does, body part, thing, big words on screen).
Acts: change (a part changes size), grow (a part grows on, or "heart" = an inside part falls in), paint,
problems (faint, swell, freeze, overheat, fall, sink, stuck, confused), danger (a hunter comes), defend,
xray, fact. The name is said only at the end. "Did God really make this? Or is this just evolution?" is added after."""

S = {}


def add(animal, cap, *beats, name=None):
    S[animal] = dict(name=name or animal, caption=cap,
                     beats=[dict(say=b[0], act=b[1], part=b[2], thing=b[3], big=b[4]) for b in beats])


# ---------------- land animals ----------------
add('giraffe', 'It has the same number of neck bones as you.',
    ("You stretch a horse's neck. Six feet!", 'change', 'neck', '', '6 FT NECK'),
    ("It faints! No blood can reach its brain!", 'faint', '', '', 'NO BLOOD!'),
    ("So you give it a giant heart.", 'grow', '', 'heart', 'GIANT HEART'),
    ("But when it drinks, its head floods!", 'swell', 'head', '', 'TOO MUCH!'),
    ("So you add tiny valves in its neck. Like doors.", 'xray', '', '', 'VALVES'),
    ("Then a lion comes!", 'danger', '', 'lion', 'LION!'),
    ("One kick. It can kill a lion!", 'defend', '', 'kick', 'BAM!'),
    ("You just built a giraffe!", 'reveal', '', '', ''))

add('elephant', 'Its nose has more muscles than your whole body.',
    ("You blow up a horse. Six tons!", 'change', 'body', '', '6 TONS'),
    ("It overheats! Too big to cool down!", 'overheat', '', '', 'TOO HOT!'),
    ("So you give it giant ears. Like fans!", 'grow', '', 'big_ears', 'EAR FANS'),
    ("But its head is too heavy to reach the water!", 'stuck', '', '', 'STUCK!'),
    ("So you stretch its nose. Two meters!", 'grow', '', 'trunk', 'TRUNK'),
    ("Then a lion sneaks up!", 'danger', '', 'lion', 'LION!'),
    ("So you give it two giant teeth. Tusks!", 'grow', '', 'tusks', 'TUSKS'),
    ("One swing. Bam!", 'defend', '', 'kick', 'BAM!'),
    ("You just built an elephant!", 'reveal', '', '', ''))

add('rhino', 'Its horn is made of the same stuff as your nails.',
    ("You make a horse huge. Two tons!", 'change', 'body', '', '2 TONS'),
    ("Its legs can't hold it! It falls!", 'fall', '', '', 'OOPS!'),
    ("So you give it thick, short legs.", 'change', 'legs', '', 'TREE LEGS'),
    ("But the sun burns its skin!", 'overheat', '', '', 'TOO HOT!'),
    ("So it rolls in mud. Free sunscreen!", 'paint', '', '', 'MUD!'),
    ("Then a lion comes!", 'danger', '', 'lion', 'LION!'),
    ("So you give it a horn. Same stuff as your nails!", 'grow', '', 'nose_horn', 'NAIL HORN'),
    ("It charges. Bam!", 'defend', '', 'kick', 'BAM!'),
    ("You just built a rhino!", 'reveal', '', '', ''))

add('hippo', "It can't swim. It walks on the river floor.",
    ("You blow up a horse. Three tons!", 'change', 'body', '', '3 TONS'),
    ("The sun cooks its skin!", 'overheat', '', '', 'TOO HOT!'),
    ("So it sweats red goo. Sunscreen!", 'paint', '', '', 'RED SWEAT'),
    ("It can't swim! It sinks!", 'sink', '', '', 'IT SINKS!'),
    ("So it walks on the river floor!", 'change', 'legs', '', 'UNDERWATER WALK'),
    ("Then a crocodile comes!", 'danger', '', 'crocodile', 'CROC!'),
    ("So you open its mouth. Wider. Wider!", 'change', 'snout', '', 'HUGE JAWS'),
    ("One bite. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a hippo!", 'reveal', '', '', ''))

add('cow', 'Four stomachs. Still hungry.',
    ("You give a horse a giant belly.", 'change', 'body', '', 'BIG BELLY'),
    ("It eats grass all day. Still hungry!", 'confused', '', '', 'STILL HUNGRY'),
    ("So you give it four stomachs!", 'grow', '', 'heart', '4 STOMACHS'),
    ("Now it burps all day!", 'swell', 'body', '', 'BURP!'),
    ("Then wolves come!", 'danger', '', 'wolf', 'WOLF!'),
    ("So you add horns!", 'grow', '', 'horns', 'HORNS'),
    ("Bam!", 'defend', '', 'kick', 'BAM!'),
    ("You paint it black and white.", 'paint', '', '', 'SPOTS'),
    ("You just built a cow!", 'reveal', '', '', ''))

add('pig', "It can't sweat. So it rolls in mud.",
    ("You shrink a horse's legs.", 'change', 'legs', '', 'SHORT LEGS'),
    ("It gets too hot! It can't sweat!", 'overheat', '', '', 'TOO HOT!'),
    ("So it rolls in mud to cool down.", 'paint', '', '', 'MUD BATH'),
    ("It's hungry, but the food is underground!", 'confused', '', '', 'WHERE?'),
    ("So you give it a flat nose. A shovel!", 'grow', '', 'snout_disc', 'NOSE SHOVEL'),
    ("Then a wolf comes!", 'danger', '', 'wolf', 'WOLF!'),
    ("It charges and bites. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a pig!", 'reveal', '', '', ''))

add('zebra', 'Flies can\'t land on stripes.',
    ("You make a horse a little smaller.", 'change', 'body', '', 'SMALLER'),
    ("Flies bite it all day!", 'confused', '', '', 'OUCH!'),
    ("So you paint it with stripes. Flies can't land!", 'paint', '', '', 'STRIPES'),
    ("You give it a short mane. Like a mohawk!", 'grow', '', 'neck_mane', 'MOHAWK'),
    ("Then a lion comes!", 'danger', '', 'lion', 'LION!'),
    ("So it kicks. Hard!", 'defend', '', 'kick', 'BAM!'),
    ("You just built a zebra!", 'reveal', '', '', ''))

add('deer', 'It grows new antlers every single year.',
    ("You make a horse small and light.", 'change', 'body', '', 'LIGHT'),
    ("But a wolf sees it!", 'danger', '', 'wolf', 'WOLF!'),
    ("So it jumps. Over a car!", 'defend', '', 'run', 'BOING!'),
    ("Its babies can't run yet!", 'confused', '', '', 'TOO SLOW!'),
    ("So you give them spots. They hide in the grass!", 'paint', '', '', 'SPOTS'),
    ("You grow it antlers. Bone that grows back every year!", 'grow', '', 'antlers', 'NEW EVERY YEAR'),
    ("You just built a deer!", 'reveal', '', '', ''))

add('moose', 'Its antlers can be as wide as a car.',
    ("You make a horse huge. 700 kilos!", 'change', 'body', '', '700 KG'),
    ("It sinks in deep snow!", 'sink', '', '', 'STUCK!'),
    ("So you give it super long legs.", 'change', 'legs', '', 'STILT LEGS'),
    ("You give it antlers. As wide as a car!", 'grow', '', 'antlers', 'ANTLERS'),
    ("Then a wolf pack comes!", 'danger', '', 'wolf', 'WOLVES!'),
    ("It kicks. Wolves fly!", 'defend', '', 'kick', 'BAM!'),
    ("You just built a moose!", 'reveal', '', '', ''))

add('camel', 'The hump is not water. It is fat.',
    ("You put a giant bump on a horse's back.", 'grow', '', 'hump', 'HUMP'),
    ("Is it water? No! It's fat!", 'fact', '', '', 'FAT!'),
    ("The desert sun cooks it!", 'overheat', '', '', 'TOO HOT!'),
    ("So you give it a thick coat. It blocks the heat!", 'paint', '', '', 'SUN COAT'),
    ("Sand blows in its eyes!", 'confused', '', '', 'SAND!'),
    ("So you give it three eyelids!", 'change', 'head', '', '3 EYELIDS'),
    ("It drinks 100 liters in minutes!", 'fact', '', '', '100 LITERS'),
    ("You just built a camel!", 'reveal', '', '', ''))

add('lion', 'It sleeps 20 hours a day. The queens hunt.',
    ("You give a horse a short face. Big jaws!", 'change', 'snout', '', 'BIG JAWS'),
    ("It sleeps 20 hours a day!", 'faint', '', '', 'ZZZ'),
    ("So the females do the hunting.", 'fact', '', '', 'QUEENS HUNT'),
    ("A leopard comes for the cubs!", 'danger', '', 'leopard', 'LEOPARD!'),
    ("So you give it a giant mane. A shield for its neck!", 'grow', '', 'mane', 'NECK SHIELD'),
    ("One roar. Heard 8 km away!", 'defend', '', 'bite', 'ROAR!'),
    ("You just built a lion!", 'reveal', '', '', ''))

add('tiger', 'No two tigers have the same stripes.',
    ("You give a horse giant paws.", 'change', 'legs', '', 'BIG PAWS'),
    ("Its prey sees it coming!", 'confused', '', '', 'SPOTTED!'),
    ("So you paint it orange with stripes!", 'paint', '', '', 'STRIPES'),
    ("Deer can't see orange. To them it looks green!", 'fact', '', '', 'LOOKS GREEN'),
    ("Then a crocodile grabs it!", 'danger', '', 'crocodile', 'CROC!'),
    ("One bite. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a tiger!", 'reveal', '', '', ''))

add('cheetah', 'It runs 100 km an hour. For 30 seconds.',
    ("You make a horse thin. Very thin!", 'change', 'body', '', 'SKINNY'),
    ("Now it runs 100 km an hour!", 'fact', '', '', '100 KM/H'),
    ("Out of breath in 30 seconds!", 'faint', '', '', 'TIRED!'),
    ("So you give it a long tail. It steers!", 'change', 'tail', '', 'STEERING TAIL'),
    ("The sun blinds it!", 'confused', '', '', 'TOO BRIGHT'),
    ("So you paint black lines under its eyes.", 'paint', '', '', 'TEAR LINES'),
    ("You just built a cheetah!", 'reveal', '', '', ''))

add('leopard', 'It carries food heavier than itself up a tree.',
    ("You shrink a horse. All muscle.", 'change', 'body', '', 'MUSCLE'),
    ("Everyone can see it!", 'confused', '', '', 'SEEN!'),
    ("So you paint it with spots. It disappears!", 'paint', '', '', 'ROSETTES'),
    ("Then a lion comes to steal its food!", 'danger', '', 'lion', 'LION!'),
    ("So it drags the food up a tree!", 'defend', '', 'run', 'UP A TREE'),
    ("Food heavier than itself!", 'fact', '', '', 'HEAVY LIFT'),
    ("You just built a leopard!", 'reveal', '', '', ''))

add('wolf', 'Alone it starves. In a pack it wins.',
    ("You give a horse a long face. Sharp teeth!", 'change', 'snout', '', 'SHARP TEETH'),
    ("Its food is bigger than it is!", 'confused', '', '', 'TOO BIG!'),
    ("So you give it a family. A pack!", 'fact', '', '', 'PACK'),
    ("Winter comes. It freezes!", 'freeze', '', '', 'TOO COLD!'),
    ("So you give it two coats of fur!", 'paint', '', '', '2 COATS'),
    ("Then a bear comes!", 'danger', '', 'bear', 'BEAR!'),
    ("The whole pack bites. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a wolf!", 'reveal', '', '', ''))

add('fox', 'It hears a mouse under the snow.',
    ("You give a dog a giant fluffy tail.", 'change', 'tail', '', 'BIG TAIL'),
    ("It freezes at night!", 'freeze', '', '', 'TOO COLD!'),
    ("So it wraps the tail around like a blanket!", 'fact', '', '', 'TAIL BLANKET'),
    ("Its food hides under the snow!", 'confused', '', '', 'WHERE?'),
    ("So you give it big ears. It hears a mouse under snow!", 'change', 'head', '', 'SUPER EARS'),
    ("It jumps and dives in head first!", 'fact', '', '', 'DIVE!'),
    ("You just built a fox!", 'reveal', '', '', ''))

add('cat', 'It falls off the roof. Lands on its feet.',
    ("You shrink a dog. Much smaller.", 'change', 'body', '', 'TINY'),
    ("It falls off the roof!", 'fall', '', '', 'OOPS!'),
    ("So you give it a bendy back and a tail. It lands on its feet!", 'change', 'tail', '', 'LANDS ON FEET'),
    ("It's dark. It can't see!", 'confused', '', '', 'DARK!'),
    ("So you give it eyes that shine at night!", 'change', 'head', '', 'NIGHT EYES'),
    ("Then a fox comes!", 'danger', '', 'fox', 'FOX!'),
    ("Claws out. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a cat!", 'reveal', '', '', ''))

add('bear', "It sleeps for months. It doesn't pee once.",
    ("You blow up a horse. Big and round!", 'change', 'body', '', 'BIG'),
    ("Winter comes. No food anywhere!", 'freeze', '', '', 'NO FOOD!'),
    ("So it eats and eats. Then sleeps for months!", 'faint', '', '', 'ZZZ'),
    ("It doesn't even pee for months!", 'fact', '', '', 'NO PEE!'),
    ("Spring. It's starving!", 'confused', '', '', 'HUNGRY!'),
    ("So you give it a super nose. It smells food miles away!", 'change', 'snout', '', 'SUPER NOSE'),
    ("You just built a bear!", 'reveal', '', '', ''))

add('polar bear', 'Its fur is not white. It is clear.',
    ("You blow up a horse. On the ice!", 'change', 'body', '', 'HUGE'),
    ("It freezes!", 'freeze', '', '', 'TOO COLD!'),
    ("So you give it black skin and clear hair!", 'paint', '', '', 'CLEAR HAIR'),
    ("It sinks in the sea!", 'sink', '', '', 'IT SINKS!'),
    ("So you give it giant paws. It swims for days!", 'change', 'legs', '', 'BIG PAWS'),
    ("It can't find food!", 'confused', '', '', 'WHERE?'),
    ("So you give it a super nose. It smells a seal a mile away!", 'change', 'snout', '', 'SUPER NOSE'),
    ("You just built a polar bear!", 'reveal', '', '', ''))

add('panda', 'It eats bamboo 14 hours a day.',
    ("You make a horse round and fluffy.", 'change', 'body', '', 'FLUFFY'),
    ("It only eats bamboo!", 'confused', '', '', 'BAMBOO?!'),
    ("Bamboo has almost no food in it! It's tired!", 'faint', '', '', 'NO ENERGY'),
    ("So it eats 14 hours a day!", 'fact', '', '', '14 HOURS'),
    ("Its paws can't hold the bamboo!", 'stuck', '', '', 'SLIPS!'),
    ("So you give it a fake thumb!", 'change', 'legs', '', 'FAKE THUMB'),
    ("You paint black patches on its eyes.", 'grow', '', 'eye_patches', 'EYE PATCHES'),
    ("You just built a panda!", 'reveal', '', '', ''))

add('kangaroo', 'Its baby is born the size of a bean.',
    ("You give a dog giant back legs.", 'change', 'legs', '', 'BIG LEGS'),
    ("It can't walk! It falls!", 'fall', '', '', 'OOPS!'),
    ("So it hops. Nine meters in one jump!", 'fact', '', '', '9 M JUMP'),
    ("It tips over forward!", 'confused', '', '', 'WOBBLE!'),
    ("So you give it a thick tail. Like a fifth leg!", 'change', 'tail', '', '5TH LEG'),
    ("Its baby is born the size of a bean!", 'fact', '', '', 'BEAN BABY'),
    ("You just built a kangaroo!", 'reveal', '', '', ''))

add('rabbit', 'Its teeth never stop growing.',
    ("You shrink a dog. Give it long ears.", 'change', 'head', '', 'LONG EARS'),
    ("Then a fox comes!", 'danger', '', 'fox', 'FOX!'),
    ("So it zig-zags away!", 'defend', '', 'run', 'ZIG ZAG'),
    ("Its teeth never stop growing!", 'swell', 'snout', '', 'TEETH GROW'),
    ("So it chews all day to wear them down!", 'fact', '', '', 'CHEW!'),
    ("Its eyes see almost all the way around!", 'fact', '', '', '360°'),
    ("You just built a rabbit!", 'reveal', '', '', ''))

add('mouse', 'Its heart beats 600 times a minute.',
    ("You shrink a dog. Tiny!", 'change', 'body', '', 'TINY'),
    ("Then a snake comes!", 'danger', '', 'snake', 'SNAKE!'),
    ("It squeezes into a hole as thin as a pencil!", 'defend', '', 'run', 'SQUEEZE!'),
    ("Its heart beats 600 times a minute!", 'fact', '', '', '600 BEATS'),
    ("It's hungry all the time! So it eats 15 times a day!", 'fact', '', '', '15 MEALS'),
    ("It climbs walls! But it wobbles!", 'confused', '', '', 'WOBBLE!'),
    ("So you give it a long tail for balance.", 'change', 'tail', '', 'LONG TAIL'),
    ("You just built a mouse!", 'reveal', '', '', ''))

add('sloth', 'It poops once a week.',
    ("You give a dog long arms with hooks.", 'change', 'legs', '', 'HOOK ARMS'),
    ("It's so slow! A jaguar comes!", 'danger', '', 'leopard', 'JAGUAR!'),
    ("So green plants grow in its fur. It looks like a tree!", 'defend', '', 'hide', 'GREEN FUR'),
    ("It hangs upside down all day!", 'fact', '', '', 'UPSIDE DOWN'),
    ("It poops once a week!", 'fact', '', '', '1 POOP A WEEK'),
    ("It can hold its breath for 40 minutes!", 'fact', '', '', '40 MINUTES'),
    ("You just built a sloth!", 'reveal', '', '', ''))

add('crocodile', 'It can live a year without food.',
    ("You stretch a lizard. Five meters!", 'change', 'body', '', '5 METERS'),
    ("Its food sees it coming!", 'confused', '', '', 'SPOTTED!'),
    ("So you move its eyes and nose on top. It hides underwater!", 'change', 'head', '', 'TOP EYES'),
    ("Its skin is too soft!", 'stuck', '', '', 'TOO SOFT!'),
    ("So you give it armor. Bone plates!", 'grow', '', 'spikes', 'ARMOR'),
    ("Its bite crushes bone!", 'fact', '', '', 'CRUSH!'),
    ("It can live a year without food!", 'fact', '', '', '1 YEAR'),
    ("You just built a crocodile!", 'reveal', '', '', ''))

add('turtle', 'Its shell is part of its bones.',
    ("You flatten a dog. Short legs!", 'change', 'legs', '', 'SHORT LEGS'),
    ("Then a fox comes!", 'danger', '', 'fox', 'FOX!'),
    ("So you give it a house on its back!", 'grow', '', 'shell', 'SHELL'),
    ("It hides inside!", 'defend', '', 'hide', 'HIDE!'),
    ("Its shell is part of its bones!", 'fact', '', '', 'BONE SHELL'),
    ("It can live over 100 years!", 'fact', '', '', '100 YEARS'),
    ("You just built a turtle!", 'reveal', '', '', ''))

add('snake', 'No legs. No ears. Smells with its tongue.',
    ("You stretch a lizard. Longer!", 'change', 'body', '', 'LONG'),
    ("Its legs get in the way!", 'confused', '', '', 'LEGS?!'),
    ("So you take the legs away!", 'change', 'legs', '', 'NO LEGS'),
    ("Now it can't chew!", 'stuck', '', '', 'NO CHEW'),
    ("So its jaw stretches. It swallows food whole!", 'change', 'snout', '', 'STRETCHY JAW'),
    ("It smells with its tongue!", 'fact', '', '', 'TONGUE NOSE'),
    ("You just built a snake!", 'reveal', '', '', ''))

add('dinosaur', 'The strongest bite of any land animal ever.',
    ("You make a horse giant. Eight tons!", 'change', 'body', '', '8 TONS'),
    ("It falls forward!", 'fall', '', '', 'OOPS!'),
    ("So you give it a giant tail. It balances!", 'change', 'tail', '', 'BIG TAIL'),
    ("Its arms get tiny!", 'change', 'legs', '', 'TINY ARMS'),
    ("Its bite is the strongest ever on land!", 'fact', '', '', 'MEGA BITE'),
    ("You just built a T. rex!", 'reveal', '', '', ''), name='T. rex')

add('horse', 'It sleeps standing up.',
    ("You stretch a dog's legs. Way up!", 'change', 'legs', '', 'LONG LEGS'),
    ("Its paws slip on the grass!", 'confused', '', '', 'SLIP!'),
    ("So you give it one big toe. A hoof!", 'fact', '', '', 'ONE TOE'),
    ("It sleeps standing up!", 'fact', '', '', 'STAND SLEEP'),
    ("Then a wolf comes!", 'danger', '', 'wolf', 'WOLF!'),
    ("One kick. Bam!", 'defend', '', 'kick', 'BAM!'),
    ("You just built a horse!", 'reveal', '', '', ''))

add('dog', 'Its nose is 10,000 times better than yours.',
    ("You shrink a horse. Small and furry.", 'change', 'body', '', 'SMALL'),
    ("It's hungry. The food is hidden!", 'confused', '', '', 'WHERE?'),
    ("So you give it a super nose. 10,000 times better than yours!", 'change', 'snout', '', 'SUPER NOSE'),
    ("It gets hot. It can't sweat!", 'overheat', '', '', 'TOO HOT!'),
    ("So it pants. Tongue out!", 'fact', '', '', 'PANT PANT'),
    ("You just built a dog!", 'reveal', '', '', ''))

add('lizard', 'Its tail falls off. Then it grows back.',
    ("You flatten a dog. Legs out to the side.", 'change', 'legs', '', 'SIDE LEGS'),
    ("It gets cold. It can't move!", 'freeze', '', '', 'FROZEN!'),
    ("So it lies in the sun to warm up!", 'fact', '', '', 'SUN BATH'),
    ("Then a snake grabs its tail!", 'danger', '', 'snake', 'SNAKE!'),
    ("So the tail falls off. It runs!", 'defend', '', 'run', 'BYE TAIL!'),
    ("It grows a new one!", 'fact', '', '', 'NEW TAIL'),
    ("You just built a lizard!", 'reveal', '', '', ''))

# ---------------- sea animals ----------------
add('shark', 'It has no bones. And about 300 teeth.',
    ("You stretch a goldfish. Four meters!", 'change', 'body', '', '4 METERS'),
    ("It sinks! It has no air bag!", 'sink', '', '', 'IT SINKS!'),
    ("So you give it a giant oily liver. It floats!", 'grow', '', 'heart', 'OIL LIVER'),
    ("So you give it 300 teeth. Rows of spare ones!", 'grow', '', 'teeth', '300 TEETH'),
    ("Then an orca comes!", 'danger', '', 'orca', 'ORCA!'),
    ("It swims away. Fast!", 'defend', '', 'run', 'RUN!'),
    ("You just built a shark!", 'reveal', '', '', ''))

add('orca', 'It flips sharks upside down. They fall asleep.',
    ("You stretch a goldfish. Six tons!", 'change', 'body', '', '6 TONS'),
    ("It can't breathe underwater!", 'faint', '', '', 'NO AIR!'),
    ("So you put a hole on top of its head!", 'change', 'head', '', 'BLOWHOLE'),
    ("Then a shark comes!", 'danger', '', 'shark', 'SHARK!'),
    ("It flips it over. The shark falls asleep!", 'defend', '', 'bite', 'FLIP!'),
    ("You paint it black and white. A tuxedo!", 'paint', '', '', 'TUXEDO'),
    ("You just built an orca!", 'reveal', '', '', ''))

add('dolphin', 'Half its brain sleeps at a time.',
    ("You stretch a goldfish. Smooth and long!", 'change', 'body', '', 'LONG'),
    ("It needs air! It's drowning!", 'faint', '', '', 'NO AIR!'),
    ("So you put its nose on top of its head!", 'change', 'head', '', 'BLOWHOLE'),
    ("But if it sleeps, it drowns!", 'confused', '', '', 'ZZZ?'),
    ("So half its brain sleeps at a time!", 'fact', '', '', 'HALF ASLEEP'),
    ("Then a shark comes!", 'danger', '', 'shark', 'SHARK!'),
    ("Its friends ram it. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("You just built a dolphin!", 'reveal', '', '', ''))

add('whale', 'Its heart is the size of a small car.',
    ("You blow up a goldfish. 150 tons!", 'change', 'body', '', '150 TONS'),
    ("It's starving! Too big to feed!", 'faint', '', '', 'HUNGRY!'),
    ("So you give it a giant mouth. It gulps tiny shrimp!", 'change', 'head', '', 'MEGA GULP'),
    ("Its heart is the size of a small car!", 'grow', '', 'heart', 'CAR HEART'),
    ("Its song travels hundreds of km!", 'fact', '', '', 'LOUDEST'),
    ("You just built a blue whale!", 'reveal', '', '', ''), name='blue whale')

add('clownfish', 'Every one is born a boy.',
    ("You shrink a goldfish. Tiny!", 'change', 'body', '', 'TINY'),
    ("Then a shark comes!", 'danger', '', 'shark', 'SHARK!'),
    ("So it hides in stinging arms. They don't sting it!", 'defend', '', 'hide', 'HIDE!'),
    ("You paint it orange with white bands.", 'paint', '', '', 'BANDS'),
    ("They are all born boys. One becomes the mom!", 'fact', '', '', 'BOY TO GIRL'),
    ("You just built a clownfish!", 'reveal', '', '', ''))

add('eel', 'It zaps with 860 volts.',
    ("You stretch a goldfish. Two meters!", 'change', 'body', '', '2 METERS'),
    ("The water is muddy. It can't see!", 'confused', '', '', 'BLIND!'),
    ("So it makes tiny zaps to feel what's around!", 'fact', '', '', 'ZAP SENSE'),
    ("It can't breathe in dirty water!", 'faint', '', '', 'NO AIR!'),
    ("So it swims up and gulps air!", 'change', 'head', '', 'AIR GULP'),
    ("Then a crocodile comes!", 'danger', '', 'crocodile', 'CROC!'),
    ("860 volts. Zap!", 'defend', '', 'bite', '860 VOLTS'),
    ("You just built an electric eel!", 'reveal', '', '', ''), name='electric eel')

add('anglerfish', 'The male fuses to her. Forever.',
    ("You blow up a goldfish's head.", 'change', 'head', '', 'BIG HEAD'),
    ("It's pitch black down here!", 'confused', '', '', 'DARK!'),
    ("So you give it a glowing light on its head!", 'grow', '', 'lure', 'LAMP'),
    ("Food swims right to it!", 'fact', '', '', 'SNACK!'),
    ("Food is rare! So you give it giant teeth!", 'grow', '', 'teeth', 'GIANT TEETH'),
    ("The male is tiny. He fuses to her forever!", 'fact', '', '', 'FOREVER'),
    ("You just built an anglerfish!", 'reveal', '', '', ''))

add('pufferfish', 'Enough poison for 30 people.',
    ("You make a goldfish slow and round.", 'change', 'body', '', 'ROUND'),
    ("Then a shark comes!", 'danger', '', 'shark', 'SHARK!'),
    ("So it fills with water. Spikes out!", 'grow', '', 'spines', 'SPIKE BALL'),
    ("Too big to swallow. Bam!", 'defend', '', 'bite', 'BAM!'),
    ("It has poison. Enough for 30 people!", 'fact', '', '', 'POISON'),
    ("You just built a pufferfish!", 'reveal', '', '', ''))

add('goldfish', 'It does not forget in 3 seconds.',
    ("You shrink a fish. Tiny and round.", 'change', 'body', '', 'TINY'),
    ("It forgets everything in three seconds?", 'confused', '', '', '3 SECONDS?'),
    ("No! It remembers for months!", 'fact', '', '', 'MONTHS!'),
    ("You paint it gold.", 'paint', '', '', 'GOLD'),
    ("It can live 20 years!", 'fact', '', '', '20 YEARS'),
    ("You just built a goldfish!", 'reveal', '', '', ''))

# ---------------- birds ----------------
add('penguin', 'Dad keeps the egg on his feet for two months.',
    ("You shrink a chicken's legs.", 'change', 'legs', '', 'TINY LEGS'),
    ("It falls over on the ice!", 'fall', '', '', 'OOPS!'),
    ("So it slides on its belly!", 'fact', '', '', 'BELLY SLIDE'),
    ("It freezes! Minus 40!", 'freeze', '', '', 'MINUS 40'),
    ("So you give it four layers of feathers!", 'paint', '', '', '4 LAYERS'),
    ("Dad keeps the egg on his feet for two months!", 'fact', '', '', 'DAD DID'),
    ("You just built a penguin!", 'reveal', '', '', ''))

add('owl', 'It turns its head almost all the way around.',
    ("You give a chicken a giant round face.", 'change', 'head', '', 'BIG FACE'),
    ("It's night. It can't see!", 'confused', '', '', 'DARK!'),
    ("So you give it giant eyes!", 'fact', '', '', 'GIANT EYES'),
    ("Its eyes can't move!", 'stuck', '', '', 'STUCK!'),
    ("So its head turns almost all the way around!", 'fact', '', '', '270°'),
    ("Its wings are too loud!", 'confused', '', '', 'WHOOSH!'),
    ("So you give it soft feathers. Silent!", 'paint', '', '', 'SILENT'),
    ("You just built an owl!", 'reveal', '', '', ''))

add('flamingo', 'Shrimp make it pink.',
    ("You stretch a chicken's legs. Way up!", 'change', 'legs', '', 'LONG LEGS'),
    ("Its feet freeze in the water!", 'freeze', '', '', 'COLD FEET!'),
    ("So it stands on one leg!", 'fact', '', '', 'ONE LEG'),
    ("It can't reach its food!", 'stuck', '', '', 'TOO FAR!'),
    ("So you stretch its neck!", 'change', 'neck', '', 'LONG NECK'),
    ("It eats shrimp upside down!", 'fact', '', '', 'UPSIDE DOWN'),
    ("The shrimp turn it pink!", 'paint', '', '', 'PINK!'),
    ("You just built a flamingo!", 'reveal', '', '', ''))

add('eagle', 'It sees a rabbit 3 km away.',
    ("You give a chicken giant wings. Two meters!", 'change', 'body', '', 'BIG WINGS'),
    ("It can't find food from up high!", 'confused', '', '', 'WHERE?'),
    ("So you give it super eyes. It sees a rabbit 3 km away!", 'change', 'head', '', 'SUPER EYES'),
    ("Its food slips away!", 'stuck', '', '', 'ESCAPED!'),
    ("So you give it hook claws!", 'change', 'legs', '', 'TALONS'),
    ("You paint its head white.", 'grow', '', 'white_head', 'WHITE HEAD'),
    ("You just built an eagle!", 'reveal', '', '', ''))

add('parrot', 'It can copy your voice.',
    ("You give a chicken a giant hook beak.", 'change', 'head', '', 'HOOK BEAK'),
    ("Nuts are too hard to crack!", 'stuck', '', '', 'TOO HARD!'),
    ("Crunch! Now it cracks them!", 'fact', '', '', 'CRUNCH'),
    ("Its feet can't hold food!", 'confused', '', '', 'DROP!'),
    ("So you give it two toes forward, two back!", 'change', 'legs', '', 'HAND FEET'),
    ("You paint it every color!", 'paint', '', '', 'RAINBOW'),
    ("It can copy your voice!", 'fact', '', '', 'HELLO!'),
    ("You just built a parrot!", 'reveal', '', '', ''))

add('duck', 'Water rolls right off its back.',
    ("You put a chicken in a lake. It sinks!", 'sink', '', '', 'IT SINKS!'),
    ("So you give it webbed feet. Paddles!", 'change', 'legs', '', 'PADDLES'),
    ("Its feathers get soaked!", 'freeze', '', '', 'SOAKED!'),
    ("So it adds oil. Water rolls off!", 'paint', '', '', 'WATERPROOF'),
    ("Its food is under the water!", 'confused', '', '', 'WHERE?'),
    ("So it flips. Butt up!", 'fact', '', '', 'BUTT UP'),
    ("You just built a duck!", 'reveal', '', '', ''))

add('ostrich', 'Its egg weighs as much as 24 chicken eggs.',
    ("You stretch a chicken's legs. Huge!", 'change', 'legs', '', 'GIANT LEGS'),
    ("It's too heavy to fly!", 'confused', '', '', 'NO FLY!'),
    ("So it runs. 70 km an hour!", 'fact', '', '', '70 KM/H'),
    ("You stretch its neck. It sees danger far away!", 'change', 'neck', '', 'LONG NECK'),
    ("Then a lion comes!", 'danger', '', 'lion', 'LION!'),
    ("One kick. Bam!", 'defend', '', 'kick', 'BAM!'),
    ("Its egg weighs as much as 24 chicken eggs!", 'fact', '', '', '24 EGGS'),
    ("You just built an ostrich!", 'reveal', '', '', ''))

add('peacock', 'About 200 eyes on its tail.',
    ("You give a chicken a giant tail. Way too big!", 'change', 'body', '', 'GIANT TAIL'),
    ("It can barely fly!", 'confused', '', '', 'TOO HEAVY!'),
    ("But the females love it!", 'fact', '', '', 'WOW!'),
    ("You paint about 200 eyes on it!", 'paint', '', '', '200 EYES'),
    ("You give it a little crown.", 'grow', '', 'crest', 'CROWN'),
    ("Then a tiger comes!", 'danger', '', 'tiger', 'TIGER!'),
    ("It screams and flies up!", 'defend', '', 'run', 'SCREAM!'),
    ("You just built a peacock!", 'reveal', '', '', ''))

add('bat', 'Its wings are hands.',
    ("You shrink a chicken. Tiny!", 'change', 'body', '', 'TINY'),
    ("It can't see at night!", 'confused', '', '', 'DARK!'),
    ("So it shouts and listens to the echo!", 'fact', '', '', 'ECHO'),
    ("So you give it giant ears!", 'grow', '', 'bat_ears', 'BIG EARS'),
    ("Its legs are too weak to stand!", 'fall', '', '', 'OOPS!'),
    ("So it hangs upside down!", 'fact', '', '', 'UPSIDE DOWN'),
    ("Its wings are hands!", 'fact', '', '', 'HAND WINGS'),
    ("You just built a bat!", 'reveal', '', '', ''))

add('chicken', 'The closest living cousin of the T. rex.',
    ("You give a small bird strong legs.", 'change', 'legs', '', 'STRONG LEGS'),
    ("It can barely fly!", 'confused', '', '', 'NO FLY!'),
    ("Its closest cousin? The T. rex!", 'fact', '', '', 'T. REX COUSIN'),
    ("You give it a red crown.", 'grow', '', 'crest', 'CROWN'),
    ("Then a fox comes!", 'danger', '', 'fox', 'FOX!'),
    ("It runs and flaps!", 'defend', '', 'run', 'FLAP!'),
    ("You just built a chicken!", 'reveal', '', '', ''))


def get(animal):
    s = S.get(animal)
    if not s:
        return None
    return dict(name=s['name'], beats=[dict(b) for b in s['beats']], caption=s['caption'])
