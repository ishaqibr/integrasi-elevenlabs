"""Build the Sumatra Barat Reel (9:16, 1080x1920, 30 fps).
Usage: python3 build_reel_sumbar.py <workdir> <out.mp4>
workdir holds: vo.mp3, words.json, logo.png, map1.jpg, map2.jpg, the AI images (*.png),
fonts/Poppins-*.ttf, and v1.mp4 / v2.mp4 (the two source videos)."""
import json, re, subprocess, sys

W = sys.argv[1]; OUT = sys.argv[2]
V1, V2 = f"{W}/v1.mp4", f"{W}/v2.mp4"
FPS = 30

# (out_start, out_end, source, src_start, flags). source = V2 shot start in seconds, or an image file.
clips = [
    (0.00, 3.60, "dulang_close.png", 0, "in strong"),
    (3.60, 7.10, "aerial.png", 0, "out"),
    (7.10, 10.00, "geologist.png", 0, "in"),
    (10.00, 13.40, "v2", 9.0, "in"),            # cracked rock with quartz veins
    (13.40, 17.60, "map1.jpg", 0, "in soft"),
    (17.60, 21.60, "canyon.png", 0, "out"),
    (21.60, 25.20, "v2", 2.0, "in flip"),
    (25.20, 27.30, "v2", 16.3, "in strong"),    # gold in quartz
    (27.30, 31.20, "v2", 11.0, "out"),
    (31.20, 35.90, "v2", 19.4, "in"),           # red rusty rock
    (35.90, 40.00, "river.png", 0, "in"),
    (40.00, 43.80, "dulang_close.png", 0, "out"),
    (43.80, 47.80, "map2.jpg", 0, "in soft"),
    (47.80, 50.00, "panners.png", 0, "in"),
    (50.00, 55.20, "voc_mine.png", 0, "in"),
    (55.20, 58.40, "v2", 35.5, "out crop"),     # prospector on quartz veins
    (58.40, 61.30, "aerial.png", 0, "in"),
    (61.30, 67.80, "lab.png", 0, "in"),
    (67.80, 71.00, "sunset.png", 0, "out"),
]
END_START, END_DUR = 71.00, 3.60
TOTAL = END_START + END_DUR

inputs = ["-i", V2, "-i", V1, "-loop", "1", "-i", f"{W}/logo.png", "-i", f"{W}/vo.mp3"]
fc = []
for i, (a, b, src, ss, flags) in enumerate(clips):
    dur = b - a; n = round(dur * FPS)
    if src == "v2":
        chain = f"[0:v]trim=start={ss}:duration={dur + 0.2},setpts=PTS-STARTPTS,fps={FPS}"
        if "crop" in flags:
            chain += ",crop=844:1500:118:0"    # cut off the burned-in English caption
    else:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + 0.3:.2f}", "-i", f"{W}/{src}"]
        k = sum(1 for x in inputs if x == "-i") - 1
        chain = f"[{k}:v]fps={FPS},format=yuv420p"
    if "flip" in flags:
        chain += ",hflip"
    chain += ",scale=1620:2880:flags=lanczos,setsar=1"
    amt = 0.16 if "strong" in flags else (0.03 if "soft" in flags else 0.08)
    rate = amt / n
    z = f"{1 + amt:.4f}-{rate:.6f}*on" if "out" in flags else f"1+{rate:.6f}*on"
    chain += (f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d=1:s=1080x1920:fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS[c{i}]")
    fc.append(chain)

fc.append(f"[1:v]trim=start=49.5:duration={END_DUR},setpts=PTS-STARTPTS,fps={FPS},"
          f"scale=1080:1938:flags=lanczos,crop=1080:1920:0:9,setsar=1,format=yuv420p[end]")
fc.append("".join(f"[c{i}]" for i in range(len(clips))) + f"[end]concat=n={len(clips) + 1}:v=1:a=0[base]")
fc.append("[2:v]scale=200:-1[logo]")
fc.append(f"[base][logo]overlay=x=W-w-40:y=150:enable='lt(t,{END_START})'[withlogo]")
fc.append(f"[withlogo]ass={W}/reel_sumbar.ass:fontsdir={W}/fonts[v]")

# ---------- subtitles ----------
def ts(t):
    t = max(t, 0); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

KEY = {"emas", "patahan", "batuan", "sungai", "kuarsa", "tiga", "ketiga", "pertama", "kedua", "petunjuk",
       "indikasi", "laboratorium", "izin", "sah", "voc", "salido", "pasaman", "sijunjung", "dharmasraya",
       "solok", "alterasi", "berkarat", "acak", "apa"}
YEL, WHT = r"{\c&H0000D7FF&}", r"{\c&H00FFFFFF&}"
norm = lambda t: re.sub(r"[^a-z]", "", t.lower())

words = json.load(open(f"{W}/words.json"))
chunks, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) >= 3 or w["text"].endswith((".", ",", ":", "?", "...")):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

events = []
for k, ch in enumerate(chunks):
    start = ch[0]["start"]
    end = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ch[-1]["end"] + 0.4
    end = min(end, ch[-1]["end"] + 0.6)
    txt = " ".join((YEL if norm(w["text"]) in KEY else WHT) + w["text"].upper() for w in ch)
    events.append(f"Dialogue: 1,{ts(start)},{ts(end)},Cap,,0,0,0,,{{\\pos(540,1180)\\fad(40,0)}}{txt}")

labels = [
    (0.00, 3.40, "Hook", "PULAU EMAS"),
    (7.10, 13.40, "Label", "3 PETUNJUK EMAS"),
    (17.60, 27.30, "Label", "PETUNJUK 1 · PATAHAN"),
    (27.30, 35.90, "Label", "PETUNJUK 2 · BATUAN"),
    (35.90, 43.80, "Label", "PETUNJUK 3 · SUNGAI"),
    (47.80, 50.00, "Label", "EMAS ALUVIAL"),
    (50.00, 55.20, "Label", "SALIDO · ABAD KE-17"),
    (58.40, 61.30, "Label", "PATAHAN · BATUAN · SUNGAI"),
    (61.30, 63.80, "Label", "INDIKASI ≠ CADANGAN"),
    (63.80, 67.80, "Label", "UJI LAB · IZIN SAH"),
    (67.80, 71.00, "Label", "SUNGAI APA?"),
]
for a, b, style, text in labels:
    fx = r"{\fad(80,80)\t(0,180,\fscx108\fscy108)\t(180,320,\fscx100\fscy100)}"
    events.append(f"Dialogue: 2,{ts(a)},{ts(b)},{style},,0,0,0,,{fx}{text}")

brand = r"{\b1}KOPERASI TAMBANG\N DIGITAL NUSANTARA\N{\c&H0000D7FF&}Penulis: Ishaq Ibrahim\N{\c&H00FFFFFF&\fs24\b0}Visual ilustrasi AI"
events.append(f"Dialogue: 0,{ts(0)},{ts(END_START)},Brand,,0,0,0,,{brand}")

ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,5,90,90,0,1
Style: Hook,Poppins ExtraBold,150,&H0000D7FF,&H0000D7FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,9,4,8,60,60,380,1
Style: Label,Poppins ExtraBold,58,&H00FFFFFF,&H00FFFFFF,&H001A1AC8,&H001A1AC8,-1,0,0,0,100,100,0,0,3,14,0,8,70,70,400,1
Style: Brand,Poppins Bold,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,7,48,0,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f"{W}/reel_sumbar.ass", "w").write(ass + "\n".join(events) + "\n")

cmd = ["ffmpeg", "-v", "error", "-stats", "-y", *inputs,
       "-filter_complex", ";".join(fc) +
       f";[3:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={TOTAL},atrim=end={TOTAL},aresample=48000[a]",
       "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL}",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("done", OUT)
