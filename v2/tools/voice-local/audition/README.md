# Stage B: the full voice run (not started until a voice is chosen)

Start it detached (it runs for many hours), from this folder:

```sh
setsid nohup python3 stage_b.py qwen3-mama > /home/user/tts/stageb.log 2>&1 &
tail -f /home/user/tts/stageb.log          # progress and hours left
```

Voices: `qwen3-mama`, `qwen3-skazka` (ru + en by Qwen3, uz by VoxCPM2 in the same voice), `voxcpm2-mama`, `voxcpm2-skazka`.

- Texts come from the latest `origin/v2`. The same command resumes after any stop.
- Output: `v2/voice-samples/final/<lang>/<clip>.mp3` + `index.json`; committed and pushed every 200 clips.
- `final/failed.json` lists clips to check by ear (wrong words, or a pitch far from the voice). Redo them: add `--retry-failed`.
- Expected on 4 CPUs (estimate from the audition, 2224 clips): Qwen voice 10-14 h, VoxCPM2 voice 9-12 h.
  Uzbek retries are the least predictable part.

## On a fresh machine
Needs ffmpeg and four venvs under `$TTS_HOME` (default `/home/user/tts`), CPU torch first
(`--index-url https://download.pytorch.org/whl/cpu`):
`qwen` (py3.12: qwen-tts soundfile), `vox` (py3.12: voxcpm soundfile), `meas` (py3.12: faster-whisper librosa soundfile).
Models download from Hugging Face on first use.
