import os
import requests
from fastapi import FastAPI, Request, Response
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = "khmerai_secret_123"  

# ==========================================================
# KEYWORDS (Same as your fb_sandbox_test.py)
# ==========================================================
HARMFUL_KEYWORDS = ["jo", "scam", "phishing", "hack", "សម្លាប់", "លួច"]
OFFENSIVE_KEYWORDS = ["stupid", "idiot", "spam", "ល្ងង់", "ឆ្កួត"]

def predict_label(text):
    text = text.lower()
    for word in HARMFUL_KEYWORDS:
        if word.lower() in text: return "HARMFUL"
    for word in OFFENSIVE_KEYWORDS:
        if word.lower() in text: return "OFFENSIVE"
    return "SAFE"

def delete_comment(comment_id):
    url = f"https://graph.facebook.com/v19.0/{comment_id}"
    requests.delete(url, params={"access_token": PAGE_ACCESS_TOKEN})

def hide_comment(comment_id):
    url = f"https://graph.facebook.com/v19.0/{comment_id}"
    requests.post(url, params={"access_token": PAGE_ACCESS_TOKEN, "is_hidden": "true"})

@app.get("/")
def home():
    return {"status": "KhmerAI Guard is Running on Render!"}

@app.get("/webhook")
def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("✅ Facebook connected!")
        return Response(content=challenge, status_code=200)
    return Response(content="Forbidden", status_code=403)

@app.post("/webhook")
async def receive_comment(request: Request):
    body = await request.json()
    
    try:
        for entry in body.get('entry', []):
            for change in entry.get('changes', []):
                value = change.get('value', {})
                
                if value.get('item') == 'comment' and value.get('verb') == 'add':
                    message = value.get('message', '').lower()
                    comment_id = value.get('comment_id')
                    sender = value.get('from', {}).get('name', 'Unknown')
                    
                    label = predict_label(message)
                    print(f"💬 New Comment from {sender}: {message}")
                    print(f"    🏷️ Classification: {label}")
                    
                    if label == "HARMFUL":
                        print("    🚨 Deleting comment!")
                        delete_comment(comment_id)
                    elif label == "OFFENSIVE":
                        print("    ⚠️ Hiding comment!")
                        hide_comment(comment_id)
                        
    except Exception as e:
        print(f"Error: {e}")

    return Response(content="EVENT_RECEIVED", status_code=200)
