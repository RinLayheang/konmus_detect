import requests
import os
from dotenv import load_dotenv

load_dotenv()

PAGE_ACCESS_TOKEN = os.getenv("PAGE_ACCESS_TOKEN")
API_VERSION = "v19.0"

# ==========================================================
# INPUT YOUR KEYWORDS HERE
# Add any Khmer or English words to these lists to label them.
# ==========================================================

# LABEL 2: HARMFUL (Deletes the comment immediately)
HARMFUL_KEYWORDS = [
    "jo",
    "joo",
    "kdmv",
    "សម្លាប់",  # kill
    "លួច"     # steal
]

# LABEL 1: OFFENSIVE (Hides the comment from the public)
OFFENSIVE_KEYWORDS = [
    "stupid",
    "idiot",
    "spam",
    "ល្ងង់",    # stupid
    "ឆ្កួត"     # crazy
]

# ==========================================================

def predict_label(text):
    """
    Scans the comment text against your Keyword Lists to determine the label.
    """
    text = text.lower()
    
    # 1. Check for HARMFUL words first (highest priority)
    for word in HARMFUL_KEYWORDS:
        if word.lower() in text:
            return "HARMFUL"
            
    # 2. Check for OFFENSIVE words next
    for word in OFFENSIVE_KEYWORDS:
        if word.lower() in text:
            return "OFFENSIVE"
            
    # 3. If no keywords are found, it is SAFE (Label 0)
    return "SAFE"

def fetch_all_posts():
    url = f"https://graph.facebook.com/{API_VERSION}/me/posts"
    response = requests.get(url, params={"access_token": PAGE_ACCESS_TOKEN, "fields": "id,message"})
    return response.json().get("data", [])

def fetch_comments_for_post(post_id):
    url = f"https://graph.facebook.com/{API_VERSION}/{post_id}/comments"
    response = requests.get(url, params={"access_token": PAGE_ACCESS_TOKEN, "fields": "id,message,from"})
    return response.json().get("data", [])

def delete_comment(comment_id):
    print(f"    🧨 API: Deleting comment {comment_id} from Facebook")
    requests.delete(f"https://graph.facebook.com/{API_VERSION}/{comment_id}", params={"access_token": PAGE_ACCESS_TOKEN})

def hide_comment(comment_id):
    print(f"    🙈 API: Hiding comment {comment_id} on Facebook")
    requests.post(f"https://graph.facebook.com/{API_VERSION}/{comment_id}", params={"access_token": PAGE_ACCESS_TOKEN, "is_hidden": "true"})

def main():
    print("\n=== KhmerAI Guard: Keyword Routing System ===")
    
    if not PAGE_ACCESS_TOKEN:
        print("⚠️ Missing PAGE_ACCESS_TOKEN in .env")
        return
        
    posts = fetch_all_posts()
    if not posts:
        print("No posts found. Make sure your token is correct and your page has posts!")
        return
        
    for post in posts:
        comments = fetch_comments_for_post(post['id'])
        for comment in comments:
            msg = comment.get('message', '')
            author = comment.get('from', {}).get('name', 'Unknown')
            
            print(f"\n💬 {author}: '{msg}'")
            
            # Predict the label based on keywords
            label = predict_label(msg)
            print(f"    🏷️ Classification: {label}")
            
            if label == "HARMFUL":
                print("    🚨 Action: Deleting comment")
                delete_comment(comment['id'])
                
            elif label == "OFFENSIVE":
                print("    ⚠️ Action: Hiding comment from public view")
                hide_comment(comment['id'])
                
            elif label == "SAFE":
                print("    ✅ Action: Leave up")

if __name__ == "__main__":
    main()
