# Lab 6: Voice agents (speech to text, model, text to speech)

**What you build.** ShopKart's phone line: sample recordings of callers (made with a computer voice, so you can use them freely; they are not real callers), voice activity detection written from scratch, an end-of-turn rule, speech to text with Whisper, word error rate, a full timed voice turn, barge-in handling, and the number rules that make phone agents work.

**Why an FDE needs it.** Voice is a common customer ask (support lines, collections, appointment booking). It fails for reasons text agents never meet: cutting people off, long silences, misheard digits, talking over the caller. Interviewers ask about latency budgets and turn-taking.

**Time.** About 2.5 hours.

## Words used here
- **Sample rate**: numbers per second of audio. 16,000 per second is standard for speech models.
- **dB (decibels)**: loudness on a log scale. 0 dB is the loudest possible; speech sits around -30 to -10, silence near -60.
- **VAD (voice activity detection)**: deciding which 20 ms frames contain speech.
- **End of turn (endpointing)**: deciding the caller has finished, usually after some silence.
- **STT / TTS**: speech to text; text to speech.
- **WER (word error rate)**: (substitutions + deletions + insertions) / words in the reference.
- **Barge-in**: the caller talks while the agent is speaking.
- **Time to first audio**: how long the caller hears silence after they stop talking.

## Set up (Mac commands; on Linux or Windows see the main README)
```bash
cd m06-voice
uv venv && source .venv/bin/activate
uv pip install -e .                 # includes faster-whisper; first STT run downloads 'base.en' (~150 MB) from Hugging Face
ollama pull qwen2.5:3b
afplay data/audio/u1_late.wav       # listen to a caller
```
TTS uses macOS `say` by default (nothing to install). For a nicer voice: `uv pip install -e ".[kokoro]"`, download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub releases page into this folder, and `export TTS_BACKEND=kokoro`.

## Steps and checkpoints
1. **step1_audio**: sizes and loudness. Checkpoint: 16,000 x 2 bytes = 32,000 bytes per second, 1.92 MB per minute.
2. **step2_vad**: end of turn after 300, 600 and 900 ms of silence.
   Checkpoint: 300 ms cuts off 4 of 5 callers; 600 ms still cuts off u2 and u4 (they pause between sentences); 900 ms is safe for these five but adds 0.9 s before the agent can start.
3. **step3_stt**: Whisper transcripts and WER. Checkpoint: note any misheard digits, and whether the order id still parses.
4. **step4_voice_turn**: one timed turn. Checkpoint: list your stage times; which is biggest on your Mac? Then run it with `CALLER=stranger`: no order details and no credit.
   **step4b_caller_check**: an order number is not proof of who is calling, so a one-time code goes to the phone on the account. Checkpoint: one caller passes, four are refused.
5. **step5_barge_in**: the caller says "yes" while the agent talks. Checkpoint: about a third of the reply was heard; that is all that goes into the history.
6. **step6_spoken_format**: parsing spoken ids and writing for the ear. Checkpoint: 6/6.

## Find the bugs
`python3 bugs/check_bugs.py` shows 4 FAIL (no model needed). Hints: averaging a wave, the wrong denominator, missing words, too much memory. Answers: `solutions/bugs_explained.md`.

## Exercises (answers in solutions/)
- **ex1_semantic_endpoint**: short silence rule, longer only while the order number is missing.
- **ex2_field_accuracy**: why WER isn't enough; measure order-id accuracy.

## Stretch tasks
- Record yourself with QuickTime (File > New Audio Recording), export to WAV, add it with a .txt reference, and rerun steps 2 and 3. Try saying the order number quickly, then slowly.
- Try `WHISPER_MODEL=tiny.en` and `small.en`: compare WER and STT time.
- Stream the model reply into TTS sentence by sentence and measure time to first audio before and after.
- Look at Pipecat or LiveKit Agents, which run this whole loop in real time over WebRTC, and map each of your steps to their components.

## Talking about it in an interview
"I budget latency from the moment the caller stops: end-of-turn wait, STT, the model's first sentence, then TTS of that sentence, and I stream so speech starts before the reply is complete. Silence-only endpointing cuts people off at sentence pauses, so I use a short rule plus a semantic check. I support barge-in and keep only what the caller heard in the history, I check who is calling before I share an order or give money, and I read back numbers before acting." Say "in my practice lab" unless you have shipped it.

## What was and wasn't tested
Steps 1, 2, 4b, 5 and 6, both exercises and the bug checks ran end to end here on the included recordings. Steps 3 and 4 ran with stand-ins: STT read the `.mock.txt` files (one with a deliberate "for" instead of "four"), TTS was a tone, and the model was the stand-in server. Not tested: faster-whisper, macOS `say`, real Ollama models, macOS itself.
