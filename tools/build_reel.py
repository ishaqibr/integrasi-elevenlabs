import json, subprocess, sys, os

S = "/tmp/claude-0/s/448348398493/scratchpad"
U = "/root/.claude/uploads/91ad008e-bf91-59dd-8650-d066f12c01f8"
V1 = f"{U}/6be870ba-1000474920.mp4"
V2 = f"{U}/09a13e8c-c59cd762-5e75-4f24-bd64-9d354c574654-1_all_23018.mp4"
OUT = sys.argv[1]
FONT_DIR = f"{S}/fonts"

# (out_start, out_end, src, src_start, flags)
clips = [
    (0.00, 5.20, "D", 19.4, "in"),
    (5.20, 10.85, "P", 34.5, "in crop"),
    (10.85, 15.10, "R", 0.0, "in"),
    (15.10, 19.65, "R", 9.0, "out"),
    (19.65, 21.70, "G", 16.3, "in"),
    (21.70, 26.00, "D", 21.5, "out flip"),
    (26.00, 29.30, "H", 26.0, "in"),
    (29.30, 35.10, "H", 28.5, "in"),
    (35.10, 40.45, "H", 29.0, "in flip strong"),
    (40.45, 43.60, "G", 15.9, "in"),
    (43.60, 51.40, "P", 35.5, "out crop"),
    (51.40, 55.70, "H", 30.0, "out"),
]
END_START, END_DUR = 55.70, 3.60
TOTAL = END_START + END_DUR
FPS = 30

words = json.load(open(f"{S}/words.json"))

# ---------- video filter graph ----------
fc = []
for i, (a, b, src, ss, flags) in enumerate(clips):
    dur = b - a
    n = round(dur * FPS)
    chain = f"[0:v]trim=start={ss}:duration={dur + 0.2},setpts=PTS-STARTPTS,fps={FPS}"
    if "crop" in flags:
        # remove burned-in English caption (sits at 80-86% of height)
        chain += ",crop=844:1500:118:0"
    if "flip" in flags:
        chain += ",hflip"
    chain += ",scale=1620:2880:flags=lanczos,setsar=1"
    amt = 0.16 if "strong" in flags else 0.08
    rate = amt / n
    if "out" in flags:
        z = f"{1 + amt:.4f}-{rate:.6f}*on"
    else:
        z = f"1+{rate:.6f}*on"
    chain += (f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f":d=1:s=1080x1920:fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS[c{i}]")
    fc.append(chain)

# end card from the KTDN video (autorotated to 624x1120)
fc.append(f"[1:v]trim=start=49.5:duration={END_DUR},setpts=PTS-STARTPTS,fps={FPS},"
          f"scale=1080:1938:flags=lanczos,crop=1080:1920:0:9,setsar=1[end]")
concat_in = "".join(f"[c{i}]" for i in range(len(clips))) + "[end]"
fc.append(f"{concat_in}concat=n={len(clips) + 1}:v=1:a=0[base]")

# logo top-right, hidden on end card
fc.append(f"[2:v]scale=200:-1[logo]")
fc.append(f"[base][logo]overlay=x=W-w-40:y=150:enable='lt(t,{END_START})'[withlogo]")
fc.append(f"[withlogo]ass={S}/reel.ass:fontsdir={FONT_DIR}[v]")

# ---------- subtitles ----------
def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

KEY = {"emas", "emas.", "emasnya.", "kuarsa.", "gossan,", "gossan", "sulfida,", "sulfida", "pirit,",
       "karat.", "tiga", "ketiga,", "ketiga...", "laboratorium,", "menggali.", "berongga", "teroksidasi.",
       "dibuang.", "berkarat", "urat", "putih.", "bukit,", "sungai?"}
YEL = r"{\c&H0000D7FF&}"
WHT = r"{\c&H00FFFFFF&}"

chunks, cur = [], []
for w in words:
    cur.append(w)
    t = w["text"]
    if len(cur) >= 3 or t.endswith((".", ",", ":", "?", "...")):
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)

events = []
for k, ch in enumerate(chunks):
    start = ch[0]["start"]
    end = chunks[k + 1][0]["start"] if k + 1 < len(chunks) else ch[-1]["end"] + 0.4
    end = min(end, ch[-1]["end"] + 0.6)
    txt = " ".join((YEL if w["text"] in KEY else WHT) + w["text"].upper() for w in ch)
    events.append(f"Dialogue: 1,{ts(start)},{ts(end)},Cap,,0,0,0,,{{\\fad(40,0)}}{txt}")

labels = [
    (0.00, 3.00, "Hook", "JANGAN DIBUANG!"),
    (5.20, 10.85, "Label", "3 TANDA EMAS"),
    (10.85, 21.70, "Label", "TANDA 1 · URAT KUARSA"),
    (21.70, 29.30, "Label", "TANDA 2 · WARNA KARAT"),
    (29.30, 43.60, "Label", "TANDA 3 · GOSSAN"),
    (43.60, 51.40, "Label", "PENUNJUK JALAN, BUKAN EMAS"),
    (51.40, 55.70, "Label", "BUKIT ATAU SUNGAI?"),
]
for a, b, style, text in labels:
    fx = r"{\fad(80,80)\t(0,180,\fscx108\fscy108)\t(180,320,\fscx100\fscy100)}"
    events.append(f"Dialogue: 2,{ts(a)},{ts(b)},{style},,0,0,0,,{fx}{text}")

brand = r"{\b1}KOPERASI TAMBANG\N DIGITAL NUSANTARA\N{\c&H0000D7FF&}Penulis: Ishaq Ibrahim\N{\c&H00FFFFFF&\fs24\b0}Visual ilustrasi"
events.append(f"Dialogue: 0,{ts(0)},{ts(END_START)},Brand,,0,0,0,,{brand}")

ass = f"""[Script Info]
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
# captions centred at y=1180
events = [e.replace(",Cap,,0,0,0,,", ",Cap,,0,0,0,,{\\pos(540,1180)}") for e in events]
open(f"{S}/reel.ass", "w").write(ass + "\n".join(events) + "\n")

cmd = ["ffmpeg", "-v", "error", "-stats", "-y",
       "-i", V2, "-i", V1, "-loop", "1", "-i", f"{S}/logo.png", "-i", f"{S}/vo_gossan.mp3",
       "-filter_complex", ";".join(fc) +
       f";[3:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={TOTAL},atrim=end={TOTAL},aresample=48000[a]",
       "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL}",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p",
       "-r", str(FPS), "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("done", OUT)
