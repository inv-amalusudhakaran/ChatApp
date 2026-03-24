"""
Google OAuth2 login: redirect to Google, then callback exchanges code
for tokens, gets profile, creates/gets User, issues JWT, redirects to frontend.
"""
import logging
import secrets

import requests
from django.conf import settings
from django.shortcuts import redirect
from django.views import View
from django.urls import reverse

from rest_framework_simplejwt.tokens import RefreshToken

from .models import User

logger = logging.getLogger('accounts')

GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v2/userinfo'


def _get_redirect_uri(request):
    path = reverse('google_oauth_callback')
    return request.build_absolute_uri(path)


def _user_to_dict(user):
    return {
        'id': user.pk,
        'email': user.email,
        'name': user.name or '',
        'is_staff': user.is_staff,
    }


class GoogleAuthStartView(View):
    """Redirect user to Google OAuth consent screen."""
    def get(self, request):
        client_id = (getattr(settings, 'GOOGLE_CLIENT_ID', None) or '').strip()
        if not client_id:
            logger.error('GOOGLE_CLIENT_ID not set')
            frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173')
            return redirect(f'{frontend_url}/#error=google_not_configured')

        state = secrets.token_urlsafe(32)
        request.session['google_oauth_state'] = state

        redirect_uri = _get_redirect_uri(request)
        params = {
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': 'openid email profile',
            'state': state,
            'access_type': 'offline',
            'prompt': 'consent',
        }
        from urllib.parse import urlencode
        url = f'{GOOGLE_AUTH_URL}?{urlencode(params)}'
        return redirect(url)


class GoogleAuthCallbackView(View):
    """Handle callback from Google: exchange code for tokens, get user, issue JWT, redirect to frontend."""
    def get(self, request):
        frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5173').rstrip('/')
        error_url = f'{frontend_url}/#error=google_login_failed'

        # Validate state
        state = request.GET.get('state')
        session_state = request.session.pop('google_oauth_state', None)
        if not state or state != session_state:
            logger.warning('Google OAuth state mismatch')
            return redirect(error_url)

        code = request.GET.get('code')
        if not code:
            logger.warning('Google OAuth callback missing code')
            return redirect(error_url)

        client_id = getattr(settings, 'GOOGLE_CLIENT_ID', None)
        client_secret = getattr(settings, 'GOOGLE_CLIENT_SECRET', None)
        if not client_id or not client_secret:
            logger.error('Google OAuth credentials not set')
            return redirect(error_url)

        redirect_uri = _get_redirect_uri(request)

        # Exchange code for tokens
        token_resp = requests.post(
            GOOGLE_TOKEN_URL,
            data={
                'code': code,
                'client_id': client_id,
                'client_secret': client_secret,
                'redirect_uri': redirect_uri,
                'grant_type': 'authorization_code',
            },
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10,
        )
        if token_resp.status_code != 200:
            logger.warning('Google token exchange failed: %s', token_resp.text[:200])
            return redirect(error_url)

        token_data = token_resp.json()
        access_token = token_data.get('access_token')
        if not access_token:
            logger.warning('Google response missing access_token')
            return redirect(error_url)

        # Get user info
        userinfo_resp = requests.get(
            GOOGLE_USERINFO_URL,
            headers={'Authorization': f'Bearer {access_token}'},
            timeout=10,
        )
        if userinfo_resp.status_code != 200:
            logger.warning('Google userinfo failed: %s', userinfo_resp.status_code)
            return redirect(error_url)

        info = userinfo_resp.json()
        email = (info.get('email') or '').strip()
        name = (info.get('name') or info.get('email') or '').strip() or email

        if not email:
            logger.warning('Google profile missing email')
            return redirect(error_url)

        # Get or create user
        try:
            user = User.objects.get(email__iexact=email)
            if not user.name and name:
                user.name = name
                user.save(update_fields=['name'])
        except User.DoesNotExist:
            user = User.objects.create_user(
                email=email,
                password=secrets.token_urlsafe(32),
                name=name,
            )
            user.set_unusable_password()
            user.save(update_fields=['password'])
            logger.info('Created user from Google: id=%s email=%s', user.pk, user.email)
        else:
            logger.info('Google login existing user id=%s email=%s', user.pk, user.email)

        if not user.is_active:
            logger.warning('Google login for inactive user email=%s', email)
            return redirect(error_url)

        # Issue JWT
        try:
            refresh = RefreshToken.for_user(user)
            access_str = str(refresh.access_token)
            refresh_str = str(refresh)
        except Exception as e:
            logger.exception('JWT creation failed after Google auth: %s', e)
            return redirect(error_url)

        # Redirect to frontend with tokens in hash (so they are not sent to any server)
        user_dict = _user_to_dict(user)
        import json
        from urllib.parse import quote
        user_json = json.dumps(user_dict)
        user_encoded = quote(user_json, safe='')
        fragment = f'access={access_str}&refresh={refresh_str}&user={user_encoded}'
        return redirect(f'{frontend_url}/#{fragment}')
