"""Copy the finished reel into site/reels/ and add it to site/reels.json (newest first)."""
import json, os, shutil, sys, time

req = json.load(open(sys.argv[1]))
res = json.load(open("work/result.json"))
os.makedirs("site/reels", exist_ok=True)
vid = f"reels/{req['id']}.mp4"
cov = f"reels/{req['id']}.jpg"
shutil.copyfile(res["video"], "site/" + vid)
shutil.copyfile(res["cover"], "site/" + cov)
try:
    reels = json.load(open("site/reels.json"))
except Exception:
    reels = []
reels = [r for r in reels if r.get("id") != req["id"]]
reels.insert(0, dict(id=req["id"], page=req["page"], prompt=req["prompt"], issue=req.get("issue", 0),
                     title=res.get("title", ""), key=res.get("key", ""), note=res.get("note", ""), caption=res.get("caption", ""), comment=res.get("comment", ""),
                     seconds=round(res.get("seconds", 0), 1), minutes=round((time.time() - req["started"]) / 60, 1),
                     video=vid, cover=cov, made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())))
json.dump(reels, open("site/reels.json", "w"), ensure_ascii=False, indent=1)
print("saved", vid)
