import wave
import struct
import math

# Create a sample WAV file with a simple tone
sample_rate = 16000
duration = 5  # seconds
frequency = 440  # Hz

# Generate audio data (sine wave)
num_samples = sample_rate * duration
audio_data = []

for i in range(num_samples):
    # Create a sine wave with varying frequency
    sample = math.sin(2 * math.pi * frequency * i / sample_rate)
    # Vary frequency every half second to simulate speech
    if i % (sample_rate // 2) == 0:
        frequency = 440 + (i % 300)
    sample = int(sample * 32767)
    audio_data.append(sample)

# Write to WAV file
output_file = r'd:\AI Lecture Notes Generator\uploads\sample_lecture.wav'
with wave.open(output_file, 'w') as wav_file:
    wav_file.setnchannels(1)  # Mono
    wav_file.setsampwidth(2)  # 2 bytes per sample
    wav_file.setframerate(sample_rate)
    
    for sample in audio_data:
        wav_file.writeframes(struct.pack('<h', sample))

print(f'Sample audio file created: {output_file}')
