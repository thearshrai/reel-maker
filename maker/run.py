"""Make one reel.
  python maker/run.py work/request.json          all steps on this machine
  python maker/run.py plan work/request.json     step 1: script + voice (Bonjoops: the whole reel)
  python maker/run.py draw work PART PARTS       step 2: this machine's share of the 3D pictures (Zoo Body)
  python maker/run.py finish work                step 3: words, sounds, mp4 (Zoo Body)
Writes work/script.json (what was said) and work/result.json (where the video is)."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
USE_AI = os.environ.get('USE_AI') == '1'
NAMES = {'dinosaur': 'T. rex', 'whale': 'blue whale', 'eel': 'electric eel'}


def used(page):
    """what was made before, so "surprise me" picks something new"""
    try:
        reels = json.load(open(os.path.join(os.path.dirname(HERE), 'site', 'reels.json')))
    except Exception:
        return []
    return [r.get('key', '') for r in reels if r.get('page') == page]


def save_result(work, res, spec, key, note=''):
    res.update(title=spec.get('title', ''), caption=spec.get('caption', ''), comment=spec.get('comment', ''), key=key, note=note)
    json.dump(res, open(f'{work}/result.json', 'w'), ensure_ascii=False, indent=1)
    try:
        from PIL import Image
        Image.open(res['cover']).save(f'{work}/preview.jpg')
    except Exception:
        pass


def plan(req_path, all_steps=False):
    req = json.load(open(req_path))
    work = os.path.abspath(os.path.dirname(req_path))
    t0 = time.time()
    print(f"page: {req['page']}\nprompt: {req['prompt']}", flush=True)
    if req['page'] == 'bonjoops':
        from bonjoops import check, make
        spec = check.write(req['prompt'], USE_AI, used('bonjoops'))
        json.dump(spec, open(f'{work}/script.json', 'w'), ensure_ascii=False, indent=1)
        note = '' if spec.get('matched', True) else f"No story fit your words, so I made one from our list: {spec['word']}."
        res = make.make(spec, f'{work}/bj')
        save_result(work, res, spec, spec['word'], note)
        json.dump(dict(split=False), open(f'{work}/stage.json', 'w'))
        print(f"done in {(time.time() - t0) / 60:.1f} min: {res['seconds']:.1f} s reel", flush=True)
        return False
    from zoo import check, make
    spec = check.write(req['prompt'], USE_AI, used('zoo-body'))
    json.dump(spec, open(f'{work}/script.json', 'w'), ensure_ascii=False, indent=1)
    print('script:', flush=True)
    for b in spec['beats']:
        print(f"  [{b['act']}] {b['say']}  ({b.get('big', '')})", flush=True)
    make.plan(spec, f'{work}/zoo')
    json.dump(dict(split=True, animal=spec['animal'], t0=t0), open(f'{work}/stage.json', 'w'))
    if all_steps:
        make.draw(f'{work}/zoo')
        finish(work)
    return True


def draw(work, part, parts):
    from zoo import make
    make.draw(os.path.abspath(f'{work}/zoo'), part, parts)


def finish(work):
    from zoo import make
    work = os.path.abspath(work)
    spec = json.load(open(f'{work}/script.json'))
    res = make.finish(f'{work}/zoo')
    save_result(work, res, spec, spec['animal'])
    print(f"reel done: {res['seconds']:.1f} s", flush=True)


def main():
    a = sys.argv[1:]
    if a[0] == 'plan':
        split = plan(a[1])
        if os.environ.get('GITHUB_OUTPUT'):
            open(os.environ['GITHUB_OUTPUT'], 'a').write(f"split={'yes' if split else 'no'}\n")
    elif a[0] == 'draw':
        draw(a[1], int(a[2]), int(a[3]))
    elif a[0] == 'finish':
        finish(a[1])
    else:
        plan(a[0], all_steps=True)


if __name__ == '__main__':
    main()
