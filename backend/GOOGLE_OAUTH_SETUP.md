# Google OAuth Login Setup

To enable "Sign in with Google" in the ChatApp:

## 1. Google Cloud Console

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project.
3. Open **APIs & Services** → **Credentials** → **Create Credentials** → **OAuth client ID**.
4. If prompted, configure the **OAuth consent screen** (External, add your app name and support email).
5. Choose **Web application** as the application type.
6. Set **Authorized redirect URIs** to your backend callback URL, for example:
   - Local: `http://127.0.0.1:8000/api/auth/google/callback/`
   - Or: `http://localhost:8000/api/auth/google/callback/`
7. Create the client and copy the **Client ID** and **Client Secret**.

## 2. Backend environment

Set these before running the server (or add to `.env` and load them):

```bash
export GOOGLE_CLIENT_ID="your-client-id.apps.googleusercontent.com"
export GOOGLE_CLIENT_SECRET="your-client-secret"
export FRONTEND_URL="http://localhost:5173"
```

- **FRONTEND_URL**: URL of your Vue frontend (where the user is sent after a successful Google login).

## 3. Django settings (optional)

You can also set them in `backend/settings.py` (not recommended for production):

```python
GOOGLE_CLIENT_ID = 'your-client-id.apps.googleusercontent.com'
GOOGLE_CLIENT_SECRET = 'your-client-secret'
FRONTEND_URL = 'http://localhost:5173'
```

## 4. Run

1. Start the backend: `python manage.py runserver`.
2. Start the frontend: `npm run dev`.
3. On the login page, click **Sign in with Google** and complete the flow.

If Google credentials are not set, the user will be redirected back to the frontend with an error message.
