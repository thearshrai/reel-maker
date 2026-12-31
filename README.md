# Reel maker

Type a prompt on your phone, get a reel back. Free: it runs on GitHub's own computers with open tools.

**Your page:** https://thearshrai.github.io/reel-maker/

## How to use it on your phone
1. Open the page. Add it to your home screen (Share, then Add to Home Screen) so it feels like an app.
2. Pick **Zoo Body** or **Bonjoops**.
3. Type what the reel is about, or tap an idea.
4. Press **Go**. GitHub opens with your words filled in. Press **Create**.
5. Wait. Zoo Body takes about 12 minutes, Bonjoops about 6. The reel shows on the page, and GitHub tells you on the request too.
6. Tap **Save video** to keep it, or **Caption** to copy the caption.

Only you can start a reel. If anyone else opens a request, it is skipped.

## What makes the reel
- **Script:** our own checked scripts: one for each of 50 animals (maker/zoo/bank.py) and 17 French stories (maker/bonjoops/check.py). The prompt picks which one. A free AI writer (Qwen 2.5 with Ollama) is still in the code, but off: its scripts were not good enough. Set USE_AI=1 to try it.
- **Speed:** for Zoo Body, 4 GitHub computers draw the 3D pictures at the same time.
- **Voice:** Kokoro (open model).
- **Zoo Body pictures:** Blender, 3D toy animals built from code (`maker/zoo`).
- **Bonjoops pictures:** flat cartoon drawn with code (`maker/bonjoops`).
- **Sounds:** made from maths. **Video:** FFmpeg.

It makes our own reel style, not AI video. To add an animal or a French story, add it to the bank files, then run `python3 maker/choices.py`.

## Other ways to start a reel
In the GitHub app or site: Actions, then **Make a reel**, then **Run workflow**.

## Files
- `site/` the phone page and your reels
- `maker/` the reel maker
- `.github/workflows/` the steps GitHub runs

Fonts: Titan One (SIL Open Font License, see `assets/fonts`).
Emoji pictures in Bonjoops reels: Twemoji by Twitter and jdecked, CC-BY 4.0.
