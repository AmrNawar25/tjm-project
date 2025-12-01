# src/api.py
import requests

API_URL = "https://jsonplaceholder.typicode.com/posts"

def fetch_posts(limit=1):
    """
    Fetch top `limit` posts from JSONPlaceholder.
    Returns list of post dicts or empty list on error.
    """
    try:
        resp = requests.get(API_URL, timeout=6)
        resp.raise_for_status()
        posts = resp.json()
        return posts[:limit]
    except Exception as e:
        print("[ERROR] Failed to fetch posts:", e)
        return []