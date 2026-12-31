"""Short notes that the workflow posts on the request: started / result."""
import json, os, sys

repo = os.environ.get("GITHUB_REPOSITORY", "owner/reel-maker")
owner, name = repo.split("/")
SITE = f"https://{owner.lower()}.github.io/{name}/"


def started():
    page = "Zoo Body"
    try:
        r = json.load(open("work/request.json"))
        page = {"zoo-body": "Zoo Body", "bonjoops": "Bonjoops"}.get(r["page"], r["page"])
    except Exception:
        pass
    mins = "10 to 15" if page == "Zoo Body" else "5 to 8"
    print(f"Making your {page} reel now. It takes about {mins} minutes.\n\n"
          f"When it's done, it shows here and on your page: {SITE}")


def result():
    num = int(os.environ.get("NUM") or 0)
    ok = os.environ.get("MAKE") == "success"
    run = os.environ.get("RUN_URL", "")
    if not ok:
        print("Sorry, this reel didn't work. Nothing was saved.\n\n"
              f"You can try again with other words. What went wrong is here: {run}")
        return
    try:
        reels = json.load(open("site/reels.json"))
    except Exception:
        reels = []
    r = next((x for x in reels if x.get("issue") == num), None)
    if not r:
        print(f"Your reel is ready on your page: {SITE}")
        return
    vid = SITE + r["video"]
    lines = [f"Your reel is ready: **{r.get('title', 'reel')}** ({r.get('seconds', '?')} s)", ""]
    if r.get("note"):
        lines += [r["note"], ""]
    lines += [
             f"Watch or save it: {vid}", "", f"All your reels: {SITE}"]
    if os.environ.get("PAGES") not in ("success", None, ""):
        lines += ["", "The page is still updating, so the link may need a minute."]
    if r.get("caption"):
        lines += ["", "Caption idea:", "", "```", r["caption"], "```"]
    if r.get("comment"):
        lines += ["", "Pinned first comment idea:", "", "```", r["comment"], "```"]
    print("\n".join(lines))


if __name__ == "__main__":
    {"started": started, "result": result}[sys.argv[1]]()
