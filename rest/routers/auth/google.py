import os
import base64
import json
from urllib.parse import urlencode

import requests
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

router = APIRouter()


@router.get('/start-google')
async def start_google():
    client_id = os.getenv('GOOGLE_CLIENT_ID')
    if not client_id:
        raise HTTPException(status_code=500, detail='GOOGLE_CLIENT_ID not configured')

    # Redirect URI for Google to call back to our backend
    backend_callback = os.getenv('AUTH_BACKEND_BASE', 'http://localhost:8000') + '/v1/auth/google-callback'

    params = {
        'client_id': client_id,
        'redirect_uri': backend_callback,
        'response_type': 'code',
        'scope': 'openid email profile',
        'prompt': 'select_account',
        'access_type': 'offline',
    }

    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urlencode(params)
    return RedirectResponse(url)


@router.get('/google-callback')
async def google_callback(request: Request, code: str | None = None, state: str | None = None):
    if not code:
        raise HTTPException(status_code=400, detail='Missing code')

    client_id = os.getenv('GOOGLE_CLIENT_ID')
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
    backend_callback = os.getenv('AUTH_BACKEND_BASE', 'http://localhost:8000') + '/v1/auth/google-callback'

    token_url = 'https://oauth2.googleapis.com/token'
    data = {
        'code': code,
        'client_id': client_id,
        'client_secret': client_secret,
        'redirect_uri': backend_callback,
        'grant_type': 'authorization_code',
    }

    resp = requests.post(token_url, data=data, timeout=10)
    resp.raise_for_status()
    tokens = resp.json()

    id_token = tokens.get('id_token')
    access_token = tokens.get('access_token')

    # Try to get userinfo
    userinfo = {}
    try:
        ui_resp = requests.get('https://www.googleapis.com/oauth2/v3/userinfo', headers={'Authorization': f'Bearer {access_token}'}, timeout=5)
        ui_resp.raise_for_status()
        userinfo = ui_resp.json()
    except Exception:
        # Fallback: decode id_token to get claims if available
        try:
            from jose import jwt
            userinfo = jwt.get_unverified_claims(id_token) if id_token else {}
        except Exception:
            userinfo = {}

    # Build the state blob matching backend expectation
    auth_state = {
        'userInfo': userinfo,
        'tokens': {
            'accessToken': access_token,
            'idToken': id_token,
        }
    }

    state_b64 = base64.b64encode(json.dumps(auth_state).encode()).decode()

    # Redirect to frontend auth callback which will call backend /v1/auth/auth-callback
    frontend_callback_base = os.getenv('AUTH_FRONTEND_BASE', 'http://localhost:3000')
    redirect_to = frontend_callback_base.rstrip('/') + '/auth/auth-callback?state=' + state_b64
    return RedirectResponse(redirect_to)
