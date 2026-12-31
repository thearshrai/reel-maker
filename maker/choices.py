"""Writes site/choices.json: the animals and French stories the phone page offers.
Run again after changing the animal library or the story bank: python3 maker/choices.py"""
import importlib.util, json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(HERE, path))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


A = load('animals', 'zoo/animals.py')
B = load('bank', 'zoo/bank.py')
C = load('bjcheck', 'bonjoops/check.py')
animals = []
for k in sorted(A.A, key=lambda k: B.S[k]['name'].lower()):
    words = sorted({k} | {a for a, v in A.ALIASES.items() if v == k})
    animals.append(dict(key=k, name=B.S[k]['name'], words=words))
french = [dict(word=b['word'], trap=b['trap'], en=b['word_en'], trap_en=b['trap_en']) for b in C.BANK]
json.dump(dict(animals=animals, french=french), open(os.path.join(HERE, '..', 'site', 'choices.json'), 'w'), ensure_ascii=False, indent=1)
print(len(animals), 'animals,', len(french), 'French stories')
