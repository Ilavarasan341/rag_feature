import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from openai import AzureOpenAI
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient
from PyPDF2 import PdfReader
import io

# Load environment variables
load_dotenv()

app = FastAPI()

# Allow requests from React (localhost:3000 / 3001)
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

endpoint = os.getenv("ENDPOINT_URL")
subscription_key = os.getenv("AZURE_OPENAI_API_KEY")
deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

client = AzureOpenAI(
    azure_endpoint=endpoint,
    api_key=subscription_key,
    api_version="2023-03-15-preview",
)


@app.get("/")
def root():
    return {"message": "Backend is running 🚀"}

# Request body
class Question(BaseModel):
    query: str

@app.post("/ask")
def ask_question(q: Question):
    try:
        # Connect to storage
        connect_str = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        container_name = "source"
        blob_name = "Ejada JD - Senior Java Developer 1.pdf"

        blob_service_client = BlobServiceClient.from_connection_string(connect_str)
        blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)

        # Download PDF as bytes
        pdf_bytes = blob_client.download_blob().readall()
        pdf_stream = io.BytesIO(pdf_bytes)

        # Extract text from PDF
        reader = PdfReader(pdf_stream)
        document_content = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:  # check for None
                document_content += page_text + "\n"

        print(document_content[:500])  # preview first 500 characters

        # Create RAG prompt
        prompt = f"""
You are an AI assistant. Answer the question using ONLY the information in the document below.

Document:
{document_content}

Question:
{q.query}

Answer:"""

        # Send to Azure OpenAI
        response = client.chat.completions.create(
            model=deployment,
            messages=[
                {"role": "system", "content": "You are an AI assistant that answers questions based on the provided document."},
                {"role": "user", "content": prompt},
            ],
        )

        return {"answer": response.choices[0].message.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
