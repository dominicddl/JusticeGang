from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
import os
import httpx
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv("backend_python/.env")  

router = APIRouter()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY not set")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_OAUTH_CALLBACK = os.getenv("GITHUB_OAUTH_CALLBACK", "http://127.0.0.1:8000/auth/github/callback")


@router.get("/auth/github/login")
def github_login():
    authorize_url = (
        f"https://github.com/login/oauth/authorize"
        f"?client_id={GITHUB_CLIENT_ID}"
        f"&scope=repo,read:user"
        f"&redirect_uri={GITHUB_OAUTH_CALLBACK}"
    )
    return RedirectResponse(authorize_url)


@router.get("/auth/github/callback")
def github_callback(code: str):
    token_url = "https://github.com/login/oauth/access_token"
    headers = {"Accept": "application/json"}
    data = {
        "client_id": GITHUB_CLIENT_ID,
        "client_secret": GITHUB_CLIENT_SECRET,
        "code": code,
        "redirect_uri": GITHUB_OAUTH_CALLBACK,
    }

    try:
        with httpx.Client() as client:
            response = client.post(token_url, headers=headers, data=data)
            response.raise_for_status()
            token_data = response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"GitHub token request failed: {e}")

    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="Failed to get access token")

    supabase.table("github_tokens").insert({
        "provider": "github",
        "access_token": access_token
    }).execute()

    return {"message": "GitHub connected!", "token": access_token}
