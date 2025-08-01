import boto3
import json
import requests
import time
import base64

s3 = boto3.client('s3')
secretsmanager = boto3.client('secretsmanager')

BUCKET_NAME = 'ai-anchor-system-bucket1'
SECRET_NAME = 'DID_API_Key'

def get_auth_header():
    response = secretsmanager.get_secret_value(SecretId=SECRET_NAME)
    secret = json.loads(response['SecretString'])
    raw_key = secret['api_key'].strip()
    encoded_key = base64.b64encode(raw_key.encode()).decode()
    return f"Basic {encoded_key}"

def get_presigned_url(s3_key, expiration=3600):
    return s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': BUCKET_NAME, 'Key': s3_key},
        ExpiresIn=expiration
    )

def lambda_handler(event, context):
    try:
        # === Get keys from event ===
        audio_key = event['audio_key']
        image_key = event.get('image_key', 'assets/meher_image.png')  # fallback
        script_key = event['script_key']
        base_name = script_key.split('/')[-1].rsplit('.', 1)[0]
        video_key = f"videos/{base_name}.mp4"
        
        auth_header = get_auth_header()

        # === Generate presigned URLs ===
        image_url = get_presigned_url(image_key)
        audio_url = get_presigned_url(audio_key)

        # === Create video ===
        create_url = "https://api.d-id.com/talks"
        headers = {
            "Authorization": auth_header,
            "Content-Type": "application/json"
        }
        payload = {
            "source_url": image_url,
            "script": {
                "type": "audio",
                "audio_url": audio_url
            },
            "config": {
                "crop": False,
                "face_crop": False,
                }
        }

        create_resp = requests.post(create_url, headers=headers, json=payload)
        create_resp.raise_for_status()
        talk_id = create_resp.json()["id"]

        # === Poll for video generation ===
        status_url = f"https://api.d-id.com/talks/{talk_id}"
        while True:
            status_resp = requests.get(status_url, headers=headers)
            status_resp.raise_for_status()
            status_data = status_resp.json()

            if status_data["status"] == "done":
                video_url = status_data["result_url"]
                break
            elif status_data["status"] == "error":
                return {
                    "status": "Failed",
                    "error": status_data.get("error", "Unknown error")
                }
            time.sleep(2)

        # === Upload video to S3 ===
        response = requests.get(video_url, stream=True)
        s3.upload_fileobj(response.raw, BUCKET_NAME, video_key, ExtraArgs={'ContentType': 'video/mp4'})

        return {
            "status": "Success",
            "video_key": video_key,
            "video_url": f"s3://{BUCKET_NAME}/{video_key}"
        }

    except Exception as e:
        return {
            "status": "Failed",
            "error": str(e)
        }
