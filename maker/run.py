"""Make one reel: python maker/run.py work/request.json
Writes work/script.json (what was said) and work/result.json (where the video is)."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    req = json.load(open(sys.argv[1]))
    work = os.path.abspath(os.path.dirname(sys.argv[1]))
    use_ai = os.environ.get('NO_AI') != '1'
    t0 = time.time()
    print(f"page: {req['page']}\nprompt: {req['prompt']}", flush=True)
    if req['page'] == 'bonjoops':
        from bonjoops import check, make
        spec = check.write(req['prompt'], use_ai)
        json.dump(spec, open(f'{work}/script.json', 'w'), ensure_ascii=False, indent=1)
        res = make.make(spec, f'{work}/bj')
    else:
        from zoo import check, make
        spec = check.write(req['prompt'], use_ai)
        json.dump(spec, open(f'{work}/script.json', 'w'), ensure_ascii=False, indent=1)
        print('script:', flush=True)
        for b in spec['beats']:
            print(f"  [{b['act']}] {b['say']}  ({b.get('big', '')})", flush=True)
        res = make.make(spec, f'{work}/zoo')
    res.update(title=spec.get('title', ''), caption=spec.get('caption', ''), comment=spec.get('comment', ''))
    json.dump(res, open(f'{work}/result.json', 'w'), ensure_ascii=False, indent=1)
    # a small picture of the reel for the work files
    try:
        from PIL import Image
        Image.open(res['cover']).save(f'{work}/preview.jpg')
    except Exception:
        pass
    print(f"done in {(time.time() - t0) / 60:.1f} min: {res['seconds']:.1f} s reel", flush=True)


if __name__ == '__main__':
    main()
