"""Everything voice-specific in one file: audio frames, voice activity detection (VAD), word error rate (WER),
speech-to-text (STT), text-to-speech (TTS), and the spoken-number helpers that phone agents always need."""
import os, re, subprocess, shutil, json
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.join(HERE, "data", "audio")
SR = 16000                                     # 16,000 samples per second: the usual rate for speech models


def load(path, sr=SR):
    a, r = sf.read(path, dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)                     # stereo -> mono
    if r != sr:                                # simple resample by linear interpolation
        n = int(len(a) * sr / r)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
    return a


# ------------------------------------------------------------ VAD: is someone speaking?
def frame_db(a, sr=SR, ms=20):
    """Loudness of each 20 ms frame in decibels (dB) relative to full scale. Silence is about -60 dB, speech -30 to -10."""
    n = int(sr * ms / 1000)
    frames = a[: len(a) // n * n].reshape(-1, n)
    rms = np.sqrt((frames ** 2).mean(axis=1))          # root mean square: the average energy of the frame
    return 20 * np.log10(rms + 1e-10)


def vad(a, sr=SR, ms=20, threshold_db=-35, end_silence_ms=600, min_speech_ms=120):
    """Returns (speech_start_s, end_of_turn_s). End of turn = speech followed by end_silence_ms of quiet.
    None if the turn hasn't ended. Short blips under min_speech_ms are ignored."""
    db = frame_db(a, sr, ms)
    speech = db > threshold_db
    need_quiet = end_silence_ms // ms
    need_speech = max(1, min_speech_ms // ms)
    start, run, quiet = None, 0, 0
    for i, s in enumerate(speech):
        if s:
            run += 1; quiet = 0
            if start is None and run >= need_speech:
                start = (i - run + 1) * ms / 1000
        else:
            run = 0
            if start is not None:
                quiet += 1
                if quiet >= need_quiet:
                    return start, (i - quiet + 1) * ms / 1000 + end_silence_ms / 1000
    return start, None


# ------------------------------------------------------------ WER
def words(t):
    return re.sub(r"[^a-z0-9' ]", " ", t.lower()).split()


def wer(ref, hyp):
    """Word error rate = (substitutions + deletions + insertions) / number of words in the REFERENCE."""
    r, h = words(ref), words(hyp)
    d = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1): d[i][0] = i
    for j in range(len(h) + 1): d[0][j] = j
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (r[i - 1] != h[j - 1]))
    return d[len(r)][len(h)] / max(1, len(r)), d[len(r)][len(h)], len(r)


# ------------------------------------------------------------ STT
def stt(path):
    """STT_BACKEND=faster-whisper (default) uses a local Whisper model; STT_BACKEND=mock reads the .mock.txt next to the audio."""
    backend = os.getenv("STT_BACKEND", "faster-whisper")
    if backend == "mock":
        return open(path[:-4] + ".mock.txt").read().strip()
    from faster_whisper import WhisperModel           # first run downloads the model (about 150 MB for 'base')
    global _WM
    if "_WM" not in globals():
        _WM = WhisperModel(os.getenv("WHISPER_MODEL", "base.en"), device="cpu", compute_type="int8")
    segs, _ = _WM.transcribe(path, language="en", beam_size=1)
    return " ".join(s.text.strip() for s in segs)


# ------------------------------------------------------------ TTS
def tts(text, out_path):
    """TTS_BACKEND=kokoro (needs the two model files, see README), say (macOS built-in), or mock (a tone, for tests)."""
    backend = os.getenv("TTS_BACKEND", "say" if shutil.which("say") else "mock")
    if backend == "kokoro":
        from kokoro_onnx import Kokoro
        k = Kokoro(os.getenv("KOKORO_MODEL", "kokoro-v1.0.onnx"), os.getenv("KOKORO_VOICES", "voices-v1.0.bin"))
        a, r = k.create(text, voice="af_heart", speed=1.0, lang="en-us")
        sf.write(out_path, a, r)
    elif backend == "say":
        aiff = out_path[:-4] + ".aiff"
        subprocess.run(["say", "-o", aiff, text], check=True)
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", aiff, out_path], check=True)
        os.remove(aiff)
    else:
        dur = 0.065 * len(text)                         # about 15 characters per second of speech
        t = np.arange(int(SR * dur)) / SR
        sf.write(out_path, (0.2 * np.sin(2 * np.pi * 220 * t)).astype("float32"), SR)
    return len(sf.read(out_path)[0]) / sf.info(out_path).samplerate


# ------------------------------------------------------------ spoken numbers
DIGIT = {"zero": "0", "oh": "0", "o": "0", "one": "1", "two": "2", "three": "3", "four": "4", "for": "4", "five": "5",
         "six": "6", "seven": "7", "eight": "8", "nine": "9", "ate": "8", "to": "2", "too": "2"}


def parse_order_id(transcript):
    """Callers say 'O R D one zero zero four', 'order one oh oh one' or 'ORD-1004'. Return 'ORD-1004' or None.
    Speech-to-text often writes 'four' as 'for' and 'zero' as 'oh': map those too."""
    t = transcript.lower()
    m = re.search(r"ord[\s-]*(\d{4})", t)
    if m:
        return f"ORD-{m.group(1)}"
    w = words(t)
    for i in range(len(w)):
        digits = ""
        for x in w[i:]:
            if x in DIGIT and not (x == "o" and digits == "" and i + 1 < len(w) and w[i + 1] in ("r",)):
                digits += DIGIT[x]
            elif x.isdigit():
                digits += x
            else:
                break
            if len(digits) == 4:
                return f"ORD-{digits}"
    return None


def speakable(text):
    """Text for the screen -> text for the ear. 'Rs 7,999' -> '7999 rupees' (TTS reads numbers), 'ORD-1004' -> 'order 1 0 0 4'."""
    text = re.sub(r"(?:Rs\.?|₹)\s?([\d,]+)", lambda m: m.group(1).replace(",", "") + " rupees", text)
    text = re.sub(r"ORD-(\d+)", lambda m: "order " + " ".join(m.group(1)), text)
    text = text.replace("&", "and")
    return re.sub(r"\s+", " ", text).strip()


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
