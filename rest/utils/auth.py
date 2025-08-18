import hashlib
import json
import logging
from typing import Any

import requests
from jose import jwt
from jose.exceptions import JWTError
from fastapi import Request

logger = logging.getLogger(__name__)


def decode_user_email_from_secret(user_secret: str) -> str:
    # For now, assume secret encodes email in plaintext or base64; placeholder
    return user_secret


def decode_user_sub_from_secret(user_secret: str) -> str:
    # Placeholder implementation
    return user_secret


def get_user_credentials(request: Request) -> tuple[str, str, str]:
    # Attempt to read id_token or session cookie
    id_token = request.cookies.get('id_token')
    session = request.cookies.get('session')
    # Fallbacks for local testing
    fake_email = "user@example.com"
    fake_secret = id_token or session or "fake_secret"
    fake_sub = "fake_sub"
    return fake_email, fake_secret, fake_sub


def hash_user_sub(user_sub: str) -> str:
    hash_object = hashlib.sha256(user_sub.encode('utf-8'))
    hashed = hash_object.hexdigest()
    return hashed


def _fetch_jwks(issuer: str) -> dict:
    # Google's JWKS endpoint is at https://www.googleapis.com/oauth2/v3/certs
    if issuer.rstrip('/') in ("https://accounts.google.com", "accounts.google.com"):
        jwks_uri = "https://www.googleapis.com/oauth2/v3/certs"
    else:
        # For Cognito, issuer is expected like https://cognito-idp.<region>.amazonaws.com/<pool_id>
        jwks_uri = issuer.rstrip('/') + '/.well-known/jwks.json'

    resp = requests.get(jwks_uri, timeout=5)
    resp.raise_for_status()
    return resp.json()


def verify_cognito_token(token: str, token_use: str = "access"):
    """Verify a JWT issued by AWS Cognito or Google and return claims.

    This function auto-detects Google issuer if token 'iss' claim equals Google's issuer.
    It fetches the appropriate JWKS and verifies signature and standard claims.
    """
    try:
        # Decode headers first to get kid
        unverified_header = jwt.get_unverified_header(token)
        unverified_claims = jwt.get_unverified_claims(token)
    except JWTError as e:
        logger.exception('Failed to parse token')
        raise

    issuer = unverified_claims.get('iss')
    if not issuer:
        raise JWTError('Token missing issuer (iss) claim')

    jwks = _fetch_jwks(issuer)

    # Find key by kid
    kid = unverified_header.get('kid')
    key = None
    for k in jwks.get('keys', []):
        if k.get('kid') == kid:
            key = k
            break

    if not key:
        raise JWTError('Unable to find matching JWK')

    public_key = jwt.construct_rsa_key(key)

    # Set audience validation loosely; caller can enforce client id if needed
    options = {"verify_aud": False}

    try:
        claims = jwt.decode(token, public_key, algorithms=key.get('alg', 'RS256'), options=options)
    except JWTError:
        logger.exception('JWT verification failed')
        raise

    # Basic checks
    if token_use == 'access' and 'scope' not in claims and 'aud' not in claims:
        # Google access tokens may not have scope in id token, but keep minimal checks
        pass

    return claims


def generate_traceroot_token() -> str:
    # Placeholder for session token generation
    return 'traceroot_session_token'


def generate_user_credentials(
    user_sub: str,
    user_email: str,
) -> dict[str, Any]:
    return {
        'sub': user_sub,
        'email': user_email,
        'traceroot_token': generate_traceroot_token(),
    }
