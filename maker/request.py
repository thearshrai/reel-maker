"""Read the reel request (from the issue or the Run workflow form) and save it as work/request.json.
The text comes from environment variables, never from the shell, so nothing in it can run as a command."""
import json, os, re, time, unicodedata

PAGES = {"zoo-body": "zoo-body", "zoo body": "zoo-body", "zoobody": "zoo-body", "zoo": "zoo-body",
         "bonjoops": "bonjoops", "bonjoups": "bonjoops", "bonjoop": "bonjoops", "french": "bonjoops"}


def clean(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r", "")
    s = "".join(c for c in s if c == "\n" or unicodedata.category(c)[0] != "C")
    return s.strip()


def slugify(s, n=40):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return (s[:n].rstrip("-") or "reel")


def from_issue(body):
    """body looks like:
    page: zoo-body
    prompt:
    how is a giraffe built
    ---
    (anything after the --- line is ignored)"""
    body = clean(body)
    body = body.split("\n---", 1)[0]
    m = re.search(r"^\s*page\s*:\s*(.+)$", body, re.I | re.M)
    page = PAGES.get((m.group(1) if m else "zoo-body").strip().lower(), "zoo-body")
    m = re.search(r"^\s*prompt\s*:\s*(.*)$", body, re.I | re.M | re.S)
    prompt = m.group(1).strip() if m else ""
    return page, prompt


SURPRISE = ('surprise', 'random', 'any animal', 'anything', 'you pick', 'your pick', 'idk')
SHOW = {'dinosaur': 'T. rex', 'whale': 'blue whale', 'eel': 'electric eel'}


def zoo_animal(prompt):
    """the animal the prompt names, "" for surprise me, None if we can't draw it"""
    import importlib.util
    here = os.path.dirname(os.path.abspath(__file__))
    sp = importlib.util.spec_from_file_location("animals", os.path.join(here, "zoo", "animals.py"))
    A = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(A)
    a = A.find(prompt)
    if a:
        return a, A
    p = prompt.lower()
    return ("" if any(w in p for w in SURPRISE) else None), A


def main():
    ev = os.environ.get("EVENT", "workflow_dispatch")
    if ev == "issues":
        page, prompt = from_issue(os.environ.get("ISSUE_BODY", ""))
        num = int(os.environ.get("ISSUE_NUMBER") or 0)
    else:
        page = PAGES.get(clean(os.environ.get("IN_PAGE", "zoo-body")).lower(), "zoo-body")
        prompt = clean(os.environ.get("IN_PROMPT", ""))
        num = 0
    prompt = prompt[:1500]
    if not prompt:
        prompt = "surprise me"
    stamp = time.strftime("%Y%m%d-%H%M", time.gmtime())
    rid = f"{stamp}-{slugify(prompt, 28)}"
    req = dict(page=page, prompt=prompt, issue=num, id=rid, slug=rid,
               run=os.environ.get("RUN_ID", ""), started=int(time.time()))
    os.makedirs("work", exist_ok=True)
    json.dump(req, open("work/request.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(req, ensure_ascii=False))
    ok = "yes"
    if page == "zoo-body":
        a, A = zoo_animal(prompt)
        if a is None:
            ok = "no"
            names = ", ".join(sorted(SHOW.get(k, k) for k in A.A))
            open("work/nope.txt", "w").write(
                "I can't draw that animal yet, so I didn't make a reel.\n\n"
                f"Animals I can build: {names}.\n\n"
                "Try again with one of these, or write \"surprise me\".")
            print("no animal I can draw in:", prompt)
    if os.environ.get("GITHUB_OUTPUT"):
        open(os.environ["GITHUB_OUTPUT"], "a").write(f"ok={ok}\n")


if __name__ == "__main__":
    main()
