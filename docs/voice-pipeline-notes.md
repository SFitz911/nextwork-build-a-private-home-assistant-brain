# Missing voice engines: before and after

- **Before** (`01-device-and-missing-engines.json`): the only pipeline was "Home Assistant" with `stt_engine: null` and `tts_engine: null`. There were **no speech-to-text providers**, and the only TTS was `tts.google_translate_en_com`, a cloud service. So the setup could process typed text, but not local speech in or out.
- **After** (`02-private-echo-pipeline.json`): Speech-to-Phrase (`stt.speech_to_phrase`) and Piper (`tts.piper`, voice en_US-lessac-medium) were added through the Wyoming integration. The **Private Echo** pipeline uses Home Assistant (conversation) + Speech-to-Phrase + Piper.
- **Debug text run:** "turn off Workshop Light" ran intent → TTS, with reply "Turned off the switch", state off, and 18 KB of Piper audio (`private-echo-reply.mp3`).
- **Spoken run (beyond the guide):** Piper spoke "turn off workshop light". The 3 s of 16 kHz audio was streamed into the pipeline's STT stage, and Speech-to-Phrase heard "turn off Workshop Light". The intent turned the light off and Piper replied. Every stage ran locally.
- Speech-to-Phrase only recognizes sentences built from entities exposed to Assist, so it has to retrain after the helper exists (`--retrain-on-start`). Before that retrain, the same audio returned `stt-no-text-recognized`.
