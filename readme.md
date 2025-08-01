# AI Anchor System using AWS Cloud

This project automates the creation of AI-generated news anchor videos from PDF newsletters using a fully serverless architecture built on AWS.

---

## 🚀 Features

- 📄 Extracts text from PDFs using **Amazon Textract**
- 🧠 Generates spoken scripts using **LLMs** (Claude or Gemini via Vertex AI)
- 🗣️ Converts text to speech using **Amazon Polly**
- 🎥 Creates anchor videos using **D-ID API** (or HeyGen alternative)
- 🗃️ Uses **Amazon S3** for storing all inputs and outputs
- ⚙️ Entire pipeline is orchestrated using **AWS Step Functions** and **Lambda**

---

## 🧱 Architecture Overview

S3 (PDF Newsletter)
↓
OCR Agent (Textract)
↓
Script Agent (LLM)
↓
Polly Agent (TTS)
↓
Video Agent (D-ID)
↓
Validator Agent
↓
Final Video in S3

---

## 📂 Project Structure

ai-anchor-system/
├── lambdas/ # All AWS Lambda functions
│ ├── ocr-agent/
│ ├── script-agent/
│ ├── polly-agent/
│ ├── video-agent/
│ └── validator-agent/
├── step-functions/
│ └── ai_anchor_system_definition.json
├── s3/ # S3 snapshot
│ ├── inputs/ # Sample input PDFs
│ ├── scripts/ # Generated spoken scripts
│ ├── audio/ # Audio from Polly
│ ├── video/ # Final videos
│ └── assets/ # Anchor image
├── README.md
└── .gitignore

---

## 🔧 Technologies Used

| Tool / Service       | Purpose                                  |
|----------------------|------------------------------------------|
| Amazon Textract      | OCR to extract text from PDF             |
| Amazon Polly         | Neural TTS for anchor voice              |
| Claude 3 / Gemini    | LLM for script generation                |
| D-ID / HeyGen        | Video generation with AI avatar          |
| AWS S3               | File storage                             |
| AWS Lambda           | Serverless compute agents                |
| AWS Step Functions   | Pipeline orchestration                   |
| AWS Secrets Manager  | API key management                       |

---

## 📁 Sample Flow

1. Upload a PDF to `inputs/`
2. OCR Agent extracts text → saved in `scripts/`
3. Script Agent writes spoken version
4. Polly Agent converts to `.mp3` in `audio/`
5. Video Agent generates `.mp4` in `video/`
6. Validator Agent finalizes or flags errors

---

## 🛠 Setup (Optional If Re-deploying)

1. Create S3 bucket and folder structure
2. Deploy Lambda functions under `lambdas/`
3. Import Step Function from `step-functions/ai_anchor_system_definition.json`
4. Add D-ID API Key to Secrets Manager under `DID_API_Key`

---

## 🧑‍💻 Author

**Saish Adav**  
Cloud Intern | AI Project Developer  
🔗 [linkedin.com/in/saishadav](https://www.linkedin.com/in/saishadav)

---

## 📌 Status

✅ **Completed** – ready for demo, academic submission, or portfolio.
