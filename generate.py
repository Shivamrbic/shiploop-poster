"""Makes one 18-second Reel per puzzle in puzzles.json, into docs/."""
import json, math, struct, subprocess, textwrap, wave, os, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 18
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TEAL, WHITE, YEL, MUTE = (45,212,191), (245,247,255), (250,204,21), (148,163,255)

def background():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(28-14*t), int(33-14*t), int(72-40*t)))
    return im

def block(d, y, s, size, col, width=22):
    for line in textwrap.wrap(s, width, break_long_words=False, break_on_hyphens=False):
        f = ImageFont.truetype(FONT, size)
        while d.textlength(line, font=f) > W - 140:
            size -= 2; f = ImageFont.truetype(FONT, size)
        d.text(((W - d.textlength(line, font=f)) / 2, y), line, font=f, fill=col)
        y += int(size * 1.35)
    return y

def frame(bg, p, t):
    code = p["code"]  # keep to plain characters: the font has no emoji
    im = bg.copy(); d = ImageDraw.Draw(im)
    block(d, 230, "SHIPLOOP DEV", 40, MUTE)
    if t < 8:
        # Shorter text size for long snippets so they stay above the question.
        block(d, 450, code, 110 if len(code) <= 18 else 72, TEAL, 18 if len(code) <= 18 else 24)
        block(d, 850, "What is the answer?", 72, WHITE)
        if t < 3:
            block(d, 1120, "You have 5 seconds", 58, YEL)
        else:
            block(d, 1080, str(max(1, 5 - int(t - 3))), 260, YEL)
            d.rectangle([140, 1420, 140 + int(800 * (1 - (t - 3) / 5)), 1450], fill=YEL)
    else:
        block(d, 520, p["answer"], 150, TEAL, 18)
        block(d, 850, p["why"], 66, WHITE, 24)
        if t > 14:
            block(d, 1300, "Did you get it? Comment below", 56, YEL, 30)
    return im

def sounds(path):
    rate = 44100; a = [0.0] * (rate * DUR)
    def tone(at, hz, length, vol, decay):
        s = int(at * rate)
        for i in range(int(length * rate)):
            a[s+i] += vol * math.sin(2*math.pi*hz*i/rate) * math.exp(-decay*i/rate)
    tone(0, 660, .4, .5, 8)
    for k in range(5):
        tone(3+k, 1000, .12, .5, 30)
    for hz in (523, 659, 784):
        tone(8, hz, 1.2, .25, 3)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x))*32000)) for x in a))

def main():
    os.makedirs("docs", exist_ok=True)
    bg = background()
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "sfx.wav"); sounds(wav)
        for p in json.load(open("puzzles.json", encoding="utf-8")):
            out = f"docs/{p['id']}.mp4"
            if os.path.exists(out):
                continue
            proc = subprocess.Popen(
                ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
                 "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",wav,
                 "-c:v","libx264","-pix_fmt","yuv420p","-crf","22","-g","60",
                 "-c:a","aac","-b:a","128k","-ar","44100","-movflags","+faststart","-shortest",out],
                stdin=subprocess.PIPE)
            cache = {}
            for i in range(DUR * FPS):
                t = i / FPS
                key = i if 3 <= t < 8 else (0 if t < 3 else 1 if t <= 14 else 2)
                if key not in cache:
                    cache[key] = frame(bg, p, t).tobytes()
                proc.stdin.write(cache[key])
            proc.stdin.close()
            if proc.wait():
                raise SystemExit(f"ffmpeg failed for {p['id']}")
            print("made", out)

if __name__ == "__main__":
    main()
