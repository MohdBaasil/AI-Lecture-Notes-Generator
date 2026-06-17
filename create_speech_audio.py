#!/usr/bin/env python
"""Generate sample audio with speech-like content using available libraries"""
import os
import numpy as np
import soundfile as sf

# Create output directory
os.makedirs('uploads', exist_ok=True)

# Parameters for speech-like audio
sample_rate = 16000  # Standard for speech
duration = 5  # seconds
num_samples = sample_rate * duration

# Create a more complex waveform that resembles speech
# Mix multiple frequencies to simulate speech patterns
t = np.arange(num_samples) / sample_rate
audio = np.zeros(num_samples)

# Add multiple frequency components to simulate speech
frequencies = [200, 400, 600, 800, 1000, 1200, 1500, 2000, 2500, 3000]
for freq in frequencies:
    # Vary amplitude over time for natural speech-like variation
    envelope = 0.5 * (1 + 0.3 * np.sin(2 * np.pi * 2 * t))  # 2 Hz modulation
    audio += envelope * 0.1 * np.sin(2 * np.pi * freq * t)

# Add some amplitude modulation to make it sound more like speech
modulation_freq = 5
modulation = 0.3 * (1 + np.sin(2 * np.pi * modulation_freq * t))
audio = audio * modulation

# Normalize to prevent clipping
audio = audio / np.max(np.abs(audio)) * 0.8

output_file = os.path.join('uploads', 'sample_lecture_audio.wav')

print(f"Generating speech-like audio: {output_file}")

# Save as WAV file
sf.write(output_file, audio, sample_rate, subtype='PCM_16')

if os.path.exists(output_file):
    file_size = os.path.getsize(output_file)
    print(f"\n✅ Audio file created successfully!")
    print(f"   File: {output_file}")
    print(f"   Size: {file_size} bytes")
    print(f"   Duration: {duration} seconds")
    print(f"   Sample rate: {sample_rate} Hz")
else:
    print(f"\n❌ Failed to create audio file")
