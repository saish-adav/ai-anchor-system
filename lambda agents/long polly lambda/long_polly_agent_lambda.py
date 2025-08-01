import boto3
import os
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote_plus

s3 = boto3.client('s3')
polly = boto3.client('polly')

BUCKET_NAME = 'ai-anchor-system-bucket1'
SCRIPT_PREFIX = 'scripts/'
AUDIO_PREFIX = 'audio/'
VOICE_ID = 'Kajal'
CHUNK_SIZE = 2500 

def get_latest_script_key():
    response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=SCRIPT_PREFIX)
    scripts = [s for s in response.get('Contents', []) if s['Key'].endswith('.txt')]

    if not scripts:
        raise Exception("No script files found.")

    latest_file = max(scripts, key=lambda x: x['LastModified'])
    return latest_file['Key']

def escape_ssml(text):
    # Escape XML special characters
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
    )

def remove_unsupported_characters(text):
    return re.sub(r'[^\x20-\x7E\n]', '', text)  

def enrich_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    enriched = []
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        escaped_sentence = escape_ssml(sentence)
        if sentence.endswith('?'):
            enriched.append(escaped_sentence + '<break time="400ms"/>')
        elif sentence.endswith('!'):
            enriched.append(f"<emphasis level='moderate'>{escaped_sentence}</emphasis><break time='500ms'/>")
        else:
            enriched.append(escaped_sentence + '<break time="300ms"/>')
    return ''.join(enriched)

def lambda_handler(event, context):
    script_key = get_latest_script_key()
    base_name = os.path.splitext(os.path.basename(script_key))[0]
    audio_key = f"{AUDIO_PREFIX}{base_name}_spoken.mp3"

    # Read and clean script
    obj = s3.get_object(Bucket=BUCKET_NAME, Key=script_key)
    raw_text = obj['Body'].read().decode('utf-8')
    clean_text = remove_unsupported_characters(raw_text)
    enriched_text = enrich_sentences(clean_text)  

    chunks = [enriched_text[i:i + CHUNK_SIZE] for i in range(0, len(enriched_text), CHUNK_SIZE)]
    full_audio = b''

    for idx, chunk in enumerate(chunks):
        ssml_chunk = f"<speak><prosody rate='85%'>{chunk}</prosody></speak>"

        # Validate XML
        try:
            ET.fromstring(ssml_chunk)
        except ET.ParseError as e:
            print(f"[ERROR] XML malformed in chunk {idx + 1}: {e}")
            continue

        print(f"[INFO] Synthesizing chunk {idx + 1}/{len(chunks)}")
        print(ssml_chunk)

        try:
            response = polly.synthesize_speech(
                TextType='ssml',
                Text=ssml_chunk,
                OutputFormat='mp3',
                VoiceId=VOICE_ID,
                Engine='neural'
            )
            full_audio += response['AudioStream'].read()
        except polly.exceptions.InvalidSsmlException as e:
            print(f"[ERROR] Polly rejected chunk {idx + 1}: {str(e)}")
            continue

    if not full_audio:
        raise Exception("All chunks failed. No audio synthesized.")

    # Upload result
    s3.put_object(Bucket=BUCKET_NAME, Key=audio_key, Body=full_audio)

    return {
        'status': 'Success',
        'script_key': script_key,
        'audio_key': audio_key,
        'chunks': len(chunks)
    }
