#!/usr/bin/env python
"""Test API endpoints for the Lecture Notes Generator"""
import requests
import json

transcription_text = """Machine Learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. There are three main types: supervised learning, unsupervised learning, and reinforcement learning. In supervised learning, the algorithm learns from labeled data where each example has a correct answer. This is used for classification and regression tasks. Unsupervised learning works with unlabeled data to discover hidden patterns and structures through clustering. Reinforcement learning involves agents that learn by interacting with environments and receiving rewards or penalties. The model building process includes data collection, preprocessing, feature engineering, training, evaluation, and deployment. Deep learning with neural networks has achieved remarkable success in image recognition and natural language processing."""

print("=" * 60)
print("Testing Lecture Notes Generator API")
print("=" * 60)

# Test 1: Summarization
print("\n1. Testing /api/summarize endpoint...")
response = requests.post('http://127.0.0.1:5000/api/summarize', json={
    'text': transcription_text,
    'min_length': 50,
    'max_length': 150
})

if response.status_code == 200:
    result = response.json()
    print("✅ Summarization successful!")
    print(f"   Original length: {result['original_length']} chars")
    print(f"   Summary length: {result['summary_length']} chars")
    print(f"   Compression ratio: {result['compression_ratio']}x")
    print(f"\n   Summary:\n   {result['summary']}\n")
    
    summary = result['summary']
else:
    print(f"❌ Summarization failed: {response.status_code}")
    print(response.json())
    exit(1)

# Test 2: PDF Export
print("2. Testing /api/export-pdf endpoint...")
response = requests.post('http://127.0.0.1:5000/api/export-pdf', json={
    'title': 'Machine Learning Fundamentals - Lecture 1',
    'transcription': transcription_text,
    'summary': summary,
    'type': 'full'
})

if response.status_code == 200:
    pdf_filename = 'test_output.pdf'
    with open(pdf_filename, 'wb') as f:
        f.write(response.content)
    print(f"✅ PDF export successful!")
    print(f"   Saved to: {pdf_filename}")
    print(f"   File size: {len(response.content)} bytes")
else:
    print(f"❌ PDF export failed: {response.status_code}")
    print(response.json())

# Test 3: Key Points Extraction
print("\n3. Testing /api/extract-keypoints endpoint...")
response = requests.post('http://127.0.0.1:5000/api/extract-keypoints', json={
    'text': transcription_text,
    'num_points': 3
})

if response.status_code == 200:
    result = response.json()
    print("✅ Key points extraction successful!")
    print("   Key Points:")
    for i, point in enumerate(result['key_points'], 1):
        print(f"   {i}. {point}")
else:
    print(f"❌ Key points extraction failed: {response.status_code}")
    print(response.json())

print("\n" + "=" * 60)
print("All tests completed!")
print("=" * 60)
