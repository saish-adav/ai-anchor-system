import boto3
import os
import tempfile
import mammoth

s3 = boto3.client('s3')

def convert_docx_to_text(path):
    with open(path, "rb") as docx_file:
        result = mammoth.extract_raw_text(docx_file)
        return result.value

def lambda_handler(event, context):
    # Adjust for Step Function input
    if 'Records' in event:
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']
    else:
        bucket = 'ai-anchor-system-bucket1'  
        key = event['s3_key']

    # Only proceed for .docx files in the inputs/ folder
    if not key.startswith("inputs/") or not key.endswith(".docx"):
        return {'status': 'skipped', 'key': key}

    with tempfile.TemporaryDirectory() as tmpdir:
        download_path = os.path.join(tmpdir, os.path.basename(key))
        s3.download_file(bucket, key, download_path)

        text = convert_docx_to_text(download_path)

        output_key = key.replace('inputs/', 'scripts/').replace('.docx', '.txt')
        s3.put_object(Bucket=bucket, Key=output_key, Body=text.encode('utf-8'))

    return {
        'status': 'success',
        'input_file': key,
        'output_file': output_key
    }
