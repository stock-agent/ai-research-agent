import config
import requests
import praw
from googleapiclient.discovery import build
import google.generativeai as genai

def test_ph():
    print("Testing Product Hunt API...", end=" ")
    if not config.PH_API_KEY:
        print("❌ Missing Key")
        return
    headers = {"Authorization": f"Bearer {config.PH_API_KEY}"}
    query = "{ viewer { user { name } } }"
    try:
        res = requests.post("https://api.producthunt.com/v2/api/graphql", json={'query': query}, headers=headers)
        if res.status_code == 200: print("✅ Success")
        else: print(f"❌ Failed ({res.status_code})")
    except: print("❌ Error")

def test_reddit():
    print("Testing Reddit API...", end=" ")
    try:
        reddit = praw.Reddit(client_id=config.REDDIT_CLIENT_ID, client_secret=config.REDDIT_CLIENT_SECRET, user_agent=config.REDDIT_USER_AGENT)
        reddit.user.me()
        print("✅ Success")
    except: print("❌ Failed")

def test_youtube():
    print("Testing YouTube API...", end=" ")
    try:
        yt = build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY)
        yt.search().list(q="test", part="id", maxResults=1).execute()
        print("✅ Success")
    except: print("❌ Failed")

def test_gemini():
    print("Testing Gemini API...", end=" ")
    try:
        genai.configure(api_key=config.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        model.generate_content("Hi")
        print("✅ Success")
    except: print("❌ Failed")

if __name__ == "__main__":
    print("--- API DIAGNOSTIC TOOL ---\n")
    test_ph()
    test_reddit()
    test_youtube()
    test_gemini()
    print("\nCheck .env file if any tests failed.")
