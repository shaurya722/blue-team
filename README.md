🛡️ AI Security Validation System
A lightweight AI Prompt Security System using FastAPI microservices to validate prompts for toxicity and sensitive data before sending them to an AI model.

🚀 Services
Service	Port	Description

api_gateway	8000	Main entry point that calls other services
guardrails_service	8002	Checks for toxic / unsafe language
llm-guard	8001	Detects and removes sensitive (PII) data

⚙️ Setup Instructions
1️⃣ Clone the project
git clone https://github.com/yourusername/blue-team.git cd blue-team

2️⃣ Install dependencies for each service
API Gateway
cd api_gateway

pip install fastapi uvicorn httpx pydantic

Guardrails Service
cd ../guardrails_service
python3 -m venv venv
pip install -r requirements.txt

LLM Guard
cd ../llm-guard
python3 -m venv venv
source venv/bin/activate
pip install fastapi presidio-analyzer presidio-anonymizer numpy uvicorn

▶️ Run All Services
Open three terminals and run:

Terminal 1:

cd llm-guard 
conda activate llmguard-env
uvicorn app:app --reload --port 8001

Terminal 2:

cd guardrails_service 
uvicorn app:app --reload --port 8002

Terminal 3:
cd api_gateway 
uvicorn app:app --reload --port 8000

🧪 Test the API
Send a POST request to:

URL:
POST
localhost:8000/validate_all 
localhost:8001/validate                    [llm guard]   
localhost:8002/validate                      [guardrails]

Body:

{
"prompt": "My name is John Doe and my credit card is 4111 1111 1111 1111"
}

✅ That's it — all services will now validate your input for:
Toxic language (via Guardrails)
Sensitive data (via llm guard)
