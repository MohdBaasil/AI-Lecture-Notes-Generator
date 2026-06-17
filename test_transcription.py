#!/usr/bin/env python
"""Test audio transcription endpoint"""
import requests
import os

print("=" * 60)
print("Testing Audio Transcription")
print("=" * 60)

# Path to sample audio
audio_file = r'd:\AI Lecture Notes Generator\uploads\sample_lecture_audio.wav'

if not os.path.exists(audio_file):
    print(f"❌ Audio file not found: {audio_file}")
    exit(1)

print(f"\n📁 Audio file: {audio_file}")
print(f"📊 File size: {os.path.getsize(audio_file)} bytes")

# Upload and transcribe
print("\n1. Transcribing audio...")
try:
    with open(audio_file, 'rb') as f:
        files = {'audio': f}
        response = requests.post('http://localhost:5000/api/transcribe', files=files)
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Transcription successful!")
        print(f"   Duration: {result['duration']} seconds")
        print(f"   Characters: {result['character_count']}")
        print(f"\n   Transcription:\n   {result['transcription']}\n")
        
        transcription = result['transcription']
        
        # Now summarize
        print("2. Summarizing transcription...")
        response = requests.post('http://localhost:5000/api/summarize', json={
            'text': transcription,
            'min_length': 50,
            'max_length': 150
        })
        
        if response.status_code == 200:
            summary_result = response.json()
            print("✅ Summarization successful!")
            print(f"   Original: {summary_result['original_length']} chars")
            print(f"   Summary: {summary_result['summary_length']} chars")
            print(f"   Ratio: {summary_result['compression_ratio']}x")
            print(f"\n   Summary:\n   {summary_result['summary']}\n")
            
            summary = summary_result['summary']
            
            # Export to PDF
            print("3. Generating PDF...")
            response = requests.post('http://localhost:5000/api/export-pdf', json={
                'title': 'Sample Lecture Notes',
                'transcription': transcription,
                'summary': summary,
                'type': 'full'
            })
            
            if response.status_code == 200:
                pdf_filename = r'd:\AI Lecture Notes Generator\output\sample_lecture_notes.pdf'
                os.makedirs(os.path.dirname(pdf_filename), exist_ok=True)
                with open(pdf_filename, 'wb') as f:
                    f.write(response.content)
                print(f"✅ PDF generated successfully!")
                print(f"   Saved to: {pdf_filename}")
                print(f"   Size: {len(response.content)} bytes")
            else:
                print(f"❌ PDF generation failed: {response.status_code}")
                print(response.json())
        else:
            print(f"❌ Summarization failed: {response.status_code}")
            print(response.json())
    else:
        print(f"❌ Transcription failed: {response.status_code}")
        print(response.json())
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    exit(1)

print("\n" + "=" * 60)
print("Full pipeline test completed!")
print("=" * 60)
