Setup for Google OAuth integration

Environment variables to set:

- GOOGLE_CLIENT_ID: OAuth client ID from Google Cloud Console
- GOOGLE_CLIENT_SECRET: OAuth client secret
- GOOGLE_ISSUER: optional, defaults to https://accounts.google.com
- AUTH_BACKEND_BASE: base URL where backend is reachable (e.g. https://auth.traceroot.ai)
- AUTH_FRONTEND_BASE: base URL of the frontend (e.g. https://auth.traceroot.ai)

Routes added:

- GET /v1/auth/start-google -> Redirects user to Google consent screen
- GET /v1/auth/google-callback -> Backend callback from Google; exchanges code for tokens and redirects to frontend /auth/auth-callback?state=<base64>

Notes:
- The backend builds a base64-encoded JSON `state` that matches the existing `auth-callback` frontend flow (contains `userInfo` and `tokens`).
- Ensure `AUTH_BACKEND_BASE` and `AUTH_FRONTEND_BASE` are set in the environment deployed on auth.traceroot.ai so redirects use the correct domains.
- For production, ensure HTTPS and secure cookies.
