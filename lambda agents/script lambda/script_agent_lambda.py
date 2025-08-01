import boto3
import json
import os

def lambda_handler(event, context):
    # Determine if the Lambda was triggered by S3 event or Step Functions
    if "Records" in event:
        bucket_name = event['Records'][0]['s3']['bucket']['name']
        object_key = event['Records'][0]['s3']['object']['key']
    else:
        bucket_name = event['bucket']
        object_key = event['output_file']

    # Get the newsletter text file from S3
    s3 = boto3.client('s3')
    response = s3.get_object(Bucket=bucket_name, Key=object_key)
    input_text = response['Body'].read().decode('utf-8')

    # Claude 3 Sonnet via Bedrock 
    bedrock = boto3.client("bedrock-runtime", region_name="ap-south-1")
    modelId = "anthropic.claude-3-sonnet-20240229-v1:0"

    # Prompt for Claude 3 Sonnet
    prompt = f"""Act as a professional corporate news anchor (Meher).
Read the following newsletter and convert it into a spoken script that is formal and clear.
Keep in mind: Don't include any headings, comments, etc. Just begin with the spoken script.
Remove filler language like "Hey folks!" or "Let's get started."
Focus on clarity and tone suitable for AI voice narration.
Add logical transitions between sections. 
Output in plain text, no emojis or markdown.
Start with Greetings Everyone, not good evening or good morning. and add a short intro and outro.
{input_text}"""

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 1024,
        "temperature": 0.7
    }

    # Call Claude 3 Sonnet
    try:
        response = bedrock.invoke_model(
            modelId=modelId,
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body)
        )
        result = json.loads(response['body'].read())
        script_text = result['content'][0]['text']
    except Exception as e:
        return {
            "status": "Failed",
            "error": str(e)
        }

    # Save spoken script to S3 under scripts/ folder
    base_name = os.path.splitext(os.path.basename(object_key))[0]
    output_key = f"scripts/{base_name}_spoken_script.txt"
    s3.put_object(Bucket=bucket_name, Key=output_key, Body=script_text.encode('utf-8'))

    return {
        "status": "Success",
        "output_key": output_key,
        "script": script_text
    }
