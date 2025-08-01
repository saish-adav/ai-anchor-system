import boto3
import os

s3 = boto3.client('s3')
BUCKET_NAME = 'ai-anchor-system-bucket1'

def lambda_handler(event, context):
    video_key = event.get('video_key')
    expiry = int(event.get('expiry_seconds', 3600))  # default to 1 hour

    if not video_key:
        return {
            "status": "error",
            "message": "Missing 'video_key' in input"
        }

    try:
        url = s3.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': BUCKET_NAME,
                'Key': video_key
            },
            ExpiresIn=expiry
        )
        return {
            "status": "success",
            "download_url": url,
            "message": "Pre-signed URL generated successfully."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
