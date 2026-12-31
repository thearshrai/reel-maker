"""The free script writer: an open AI model (Qwen 2.5) running on the GitHub computer through Ollama.
Nothing is sent to any outside service: the model runs on the same machine."""
import json, os, time, urllib.request

URL = os.environ.get('OLLAMA_URL', 'http://127.0.0.1:11434')
MODEL = os.environ.get('OLLAMA_MODEL', 'qwen2.5:7b')


def ask(system, user, schema, temperature=.8, tries=2, timeout=900):
    """returns a dict that follows the schema, or raises"""
    last = None
    for i in range(tries):
        body = dict(model=MODEL, stream=False, format=schema, keep_alive='10m',
                    options=dict(temperature=temperature if i == 0 else .5, num_ctx=4096, num_predict=1400, top_p=.92),
                    messages=[dict(role='system', content=system), dict(role='user', content=user)])
        req = urllib.request.Request(URL + '/api/chat', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = json.loads(r.read())
            txt = out['message']['content']
            print(f'script writer answered in {time.time() - t0:.0f} s', flush=True)
            return json.loads(txt)
        except Exception as e:  # noqa
            last = e
            print('script writer try failed:', repr(e)[:300], flush=True)
    raise RuntimeError(f'script writer failed: {last}')


def up():
    try:
        with urllib.request.urlopen(URL + '/api/tags', timeout=5) as r:
            return r.status == 200
    except Exception:
        return False
