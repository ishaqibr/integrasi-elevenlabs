import sys, json, re, difflib, wave, numpy as np
from faster_whisper import WhisperModel
wav, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, language="id", word_timestamps=True)
hw = [x for s in segs for x in s.words]
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
sw = open(script).read().split()
sm = difflib.SequenceMatcher(a=[norm(x) for x in sw], b=[norm(x.word) for x in hw], autojunk=False)
times = [None] * len(sw)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1): times[i1 + k] = (hw[j1 + k].start, hw[j1 + k].end)
    elif j2 > j1:
        s0, e0 = hw[j1].start, hw[j2 - 1].end; n = i2 - i1
        for k in range(n): times[i1 + k] = (s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n)
# fill gaps by interpolation
for i, t in enumerate(times):
    if t is None:
        p = next(times[j][1] for j in range(i - 1, -1, -1) if times[j])
        q = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), p + 0.3)
        times[i] = (p, q)
res = [{"text": t, "start": round(s, 3), "end": round(e, 3)} for t, (s, e) in zip(sw, times)]
json.dump(res, open(out, "w"), ensure_ascii=False, indent=0)
print(len(sw), len(hw), round(sm.ratio(), 3))
print(" ".join(f"{r['text']}@{r['start']:.1f}" for r in res))
