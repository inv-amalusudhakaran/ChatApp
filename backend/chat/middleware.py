from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model

User = get_user_model()


@database_sync_to_async
def user_from_token(token_string):
    if not token_string:
        return AnonymousUser()
    try:
        from rest_framework_simplejwt.tokens import AccessToken
        from rest_framework_simplejwt.exceptions import TokenError

        validated = AccessToken(token_string)
        user_id = validated.get('user_id')
        if user_id is None:
            return AnonymousUser()
        return User.objects.get(pk=user_id)
    except (User.DoesNotExist, TokenError, KeyError, TypeError):
        return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):
    """Put authenticated user on the WebSocket scope from ?token=<JWT>."""

    async def __call__(self, scope, receive, send):
        if scope['type'] == 'websocket':
            qs = parse_qs(scope.get('query_string', b'').decode())
            token = (qs.get('token') or [None])[0]
            scope['user'] = await user_from_token(token)
        return await super().__call__(scope, receive, send)
