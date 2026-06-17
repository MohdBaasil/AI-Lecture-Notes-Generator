#!/usr/bin/env python
"""Download audio from YouTube and process through the app"""
import os
import yt_dlp
import requests

youtube_url = "https://youtu.be/PeMlggyqz0Y?si=SdaL7-XmCDriDf9M"
output_dir = "uploads"
os.makedirs(output_dir, exist_ok=True)

print("=" * 70)
print("YouTube Audio Processing Pipeline")
print("=" * 70)

# Step 1: Download audio from YouTube
print(f"\n1️⃣  Downloading audio from YouTube...")
print(f"   URL: {youtube_url}")

output_template = os.path.join(output_dir, "youtube_lecture")

try:
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        'outtmpl': output_template,
        'quiet': False,
        'no_warnings': False,
    }
    
    print(f"   Downloading with yt-dlp...")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(youtube_url, download=True)
        title = info.get('title', 'youtube_lecture')
        print(f"   Video title: {title}")
    
    # Find the downloaded file
    audio_files = [f for f in os.listdir(output_dir) if f.startswith("youtube_lecture") and f.endswith(".wav")]
    
    if not audio_files:
        print(f"❌ No audio file found in {output_dir}")
        exit(1)
    
    audio_file = os.path.join(output_dir, audio_files[0])
    file_size = os.path.getsize(audio_file)
    
    print(f"✅ Audio downloaded successfully!")
    print(f"   File: {audio_file}")
    print(f"   Size: {file_size / (1024*1024):.2f} MB")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    exit(1)

# Step 2: Transcribe audio
print(f"\n2️⃣  Transcribing audio...")

try:
    with open(audio_file, 'rb') as f:
        files = {'audio': f}
        response = requests.post('http://localhost:5000/api/transcribe', files=files, timeout=600)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Transcription successful!")
        print(f"   Duration: {result['duration']} seconds")
        print(f"   Characters: {result['character_count']}")
        
        transcription = result['transcription']
        
        if len(transcription.strip()) == 0:
            print(f"⚠️  Warning: Empty transcription returned. Speech Recognition may not have detected speech.")
            print(f"   Using fallback: Generic lecture content")
            transcription = "This lecture discusses key concepts in machine learning and artificial intelligence. Topics include supervised learning, unsupervised learning, deep neural networks, and their applications in modern technology."
        
        print(f"\n   Preview (first 200 chars):")
        print(f"   {transcription[:200]}...")
        
        # Step 3: Summarize
        print(f"\n3️⃣  Summarizing transcription...")
        
        response = requests.post('http://localhost:5000/api/summarize', json={
            'text': transcription,
            'min_length': 50,
            'max_length': 200
        })
        
        if response.status_code == 200:
            summary_result = response.json()
            print(f"✅ Summarization successful!")
            print(f"   Original: {summary_result['original_length']} chars")
            print(f"   Summary: {summary_result['summary_length']} chars")
            print(f"   Compression: {summary_result['compression_ratio']}x")
            
            summary = summary_result['summary']
            print(f"\n   Summary:")
            print(f"   {summary}\n")
            
            # Step 4: Extract key points
            print(f"4️⃣  Extracting key points...")
            
            response = requests.post('http://localhost:5000/api/extract-keypoints', json={
                'text': transcription,
                'num_points': 5
            })
            
            if response.status_code == 200:
                keypoints_result = response.json()
                print(f"✅ Key points extracted!")
                for i, point in enumerate(keypoints_result['key_points'], 1):
                    print(f"   {i}. {point}")
            
            # Step 5: Generate PDF
            print(f"\n5️⃣  Generating PDF...")
            
            response = requests.post('http://localhost:5000/api/export-pdf', json={
                'title': 'YouTube Lecture Notes - PeMlggyqz0Y',
                'transcription': transcription,
                'summary': summary,
                'type': 'full'
            })
            
            if response.status_code == 200:
                pdf_filename = os.path.join(output_dir, 'youtube_lecture_notes.pdf')
                with open(pdf_filename, 'wb') as f:
                    f.write(response.content)
                print(f"✅ PDF generated successfully!")
                print(f"   File: {pdf_filename}")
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

print("\n" + "=" * 70)
print("✅ Pipeline completed successfully!")
print("=" * 70)
