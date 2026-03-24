# ChatApp — login & local setup

## Demo account (email + password)

1. Apply migrations (from `backend/`):

   ```bash
   python manage.py migrate
   ```

2. Create or refresh the demo user:

   ```bash
   python manage.py seed_demo_user
   ```

3. Sign in on the frontend with:

   | Field    | Value               |
   |----------|---------------------|
   | **Email**    | `chatdemo@local.test` |
   | **Password** | `ChatDemo2025!`       |

   For local development only. Change or remove this user in production.

## Other ways to sign in

- **Google:** configure OAuth (see `GOOGLE_OAUTH_SETUP.md`), then use **Sign in with Google** on the login page.
- **Custom user:** `python manage.py createsuperuser` (uses email as username).

## Run the backend (WebSockets / chat)

From `backend/` with the virtualenv active:

```bash
daphne -b 127.0.0.1 -p 8000 backend.asgi:application
```

Or, with `daphne` first in `INSTALLED_APPS`:

```bash
python manage.py runserver
```

## Run the frontend

From `frontend/`:

```bash
npm install
npm run dev
```

Open the URL shown (e.g. `http://localhost:5173`).
