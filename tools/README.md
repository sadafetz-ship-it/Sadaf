# Voice clean-up tools (installed in this cloud session)

| Tool | What it does | Command |
|---|---|---|
| **audio-separator** (the engine of UVR, Ultimate Vocal Remover) | AI de-reverb / de-echo models | `audio-separator FILE -m MODEL` |
| **clean_voice.sh** | One command: AI echo removal, then voice EQ, de-ess and −14 LUFS. Works on video or audio. | `tools/clean_voice.sh in.mp4 [out.mp4] [strong\|gentle\|bs\|echo\|deecho\|max]` |
| ffmpeg | EQ, noise filters, loudness, muxing | already installed |
| faster-whisper | transcription check that words survived the clean-up | — |

Models (downloaded and tested on this podcast):

| Preset | Model | Notes |
|---|---|---|
| strong | MelBand Roformer De-Reverb by anvuew | removes the most echo; on this podcast it blurred "TikTok" into "take off" |
| **gentle (default)** | MelBand Roformer De-Reverb Less Aggressive | clear voice with every word intact (tested) |
| bs | BS-Roformer De-Reverb | alternative |
| echo | UVR-De-Echo-Aggressive | fast; for slapback echo |
| deecho | UVR-DeEcho-DeReverb | fast; echo and reverb together |
| max | strong, then echo | most aggressive; **damages words on speech**, not recommended |

Speed on this machine: about 2.6 s of processing per 1 s of audio for the Roformer models; the UVR models are much faster.

To reinstall in a new session: `pip install "audio-separator[cpu]" audioread`.

**Not installable here:** desktop apps (Descript, iZotope RX, CapCut, DaVinci Resolve, Premiere, Final Cut), which need Windows or macOS with a screen, and Adobe Podcast, which is a web app. ElevenLabs Voice Isolator and Auphonic can be called from here through their APIs if you provide an API key.
