import boto3
import os

s3 = boto3.client('s3')
BUCKET_NAME = 'ai-anchor-system-bucket1' 

def lambda_handler(event, context):
    video_key = event.get('video_key')
    
    if not video_key:
        return {"status": "error", "message": "Missing 'video_key' in input"}

    try:
        s3.head_object(Bucket=BUCKET_NAME, Key=video_key)
        return {"status": "success", "message": "Video file exists."}
    except s3.exceptions.ClientError as e:
        if e.response['Error']['Code'] == "404":
            return {"status": "not_found", "message": "Video file not found."}
        else:
            return {"status": "error", "message": str(e)}
