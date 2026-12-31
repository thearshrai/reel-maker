# Reel maker

Type a prompt on your phone, get a reel back. Free: it runs on GitHub's own computers with open tools.

**Your page:** https://thearshrai.github.io/reel-maker/

## How to use it on your phone
1. Open the page. Add it to your home screen (Share, then Add to Home Screen) so it feels like an app.
2. Pick **Zoo Body** or **Bonjoops**.
3. Type what the reel is about, or tap an idea.
4. Press **Go**. GitHub opens with your words filled in. Press **Create**.
5. Wait. Zoo Body takes about 30 minutes, Bonjoops about 15. The reel shows on the page, and GitHub tells you on the request too.
6. Tap **Save video** to keep it, or **Caption** to copy the caption.

Only you can start a reel. If anyone else opens a request, it is skipped.

## What makes the reel
- **Script:** Qwen 2.5 (7B), an open AI model, running on the GitHub computer with Ollama. Nothing is sent to an outside AI.
- **Voice:** Kokoro (open model).
- **Zoo Body pictures:** Blender, 3D toy animals built from code (`maker/zoo`).
- **Bonjoops pictures:** flat cartoon drawn with code (`maker/bonjoops`).
- **Sounds:** made from maths. **Video:** FFmpeg.

The free script writer is simpler than a big paid AI, so scripts are simpler. It makes our own reel style, not AI video.

## Other ways to start a reel
In the GitHub app or site: Actions, then **Make a reel**, then **Run workflow**.

## Files
- `site/` the phone page and your reels
- `maker/` the reel maker
- `.github/workflows/` the steps GitHub runs

Fonts: Titan One (SIL Open Font License, see `assets/fonts`).
Emoji pictures in Bonjoops reels: Twemoji by Twitter and jdecked, CC-BY 4.0.
