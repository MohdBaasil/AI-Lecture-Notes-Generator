#!/usr/bin/env python
from backend import asr_module

print('whisper_available =', asr_module.asr_processor.whisper_available)
print('model_name =', asr_module.asr_processor.whisper_model_name)
print('device =', asr_module.asr_processor.whisper_device)

print('Transcribing uploads/youtube_lecture.wav')
text = asr_module.asr_processor.transcribe_audio('uploads/youtube_lecture.wav')
print('length =', len(text))
print(text)
