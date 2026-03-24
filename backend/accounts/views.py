import logging

from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response

from rest_framework_simplejwt.tokens import RefreshToken


from .models import User

logger = logging.getLogger('accounts')


def _user_to_dict(user):
    """Build safe user payload for frontend."""
    return {
        'id': user.pk,
        'email': user.email,
        'name': user.name or '',
    }


class CustomLoginView(APIView):
    """
    Custom login view: logs attempts and returns a unified response
    with tokens and user info for the frontend.
    """
    permission_classes = []  # allow unauthenticated
    authentication_classes = []

    def post(self, request):
        email = (request.data.get('email') or '').strip()
        password = request.data.get('password') or ''

        if not email:
            logger.warning('Login attempt with missing email')
            return Response(
                {
                    'success': False,
                    'message': 'Email is required.',
                    'data': None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not password:
            logger.warning('Login attempt with missing password for email=%s', email)
            return Response(
                {
                    'success': False,
                    'message': 'Password is required.',
                    'data': None,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = authenticate(request, username=email, password=password)

        if user is None or not user.is_active:
            logger.warning('Failed login for email=%s (invalid credentials or inactive)', email)
            return Response(
                {
                    'success': False,
                    'message': 'Invalid email or password.',
                    'data': None,
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            refresh = RefreshToken.for_user(user)
            access = str(refresh.access_token)
            refresh_str = str(refresh)
        except Exception as e:
            logger.exception('JWT creation failed for user id=%s: %s', user.pk, e)
            return Response(
                {
                    'success': False,
                    'message': 'Authentication error. Please try again.',
                    'data': None,
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        logger.info(
            'Successful login for user id=%s email=%s',
            user.pk,
            user.email,
        )

        return Response(
            {
                'success': True,
                'message': 'Login successful.',
                'data': {
                    'user': _user_to_dict(user),
                    'access': access,
                    'refresh': refresh_str,
                },
            },
            status=status.HTTP_200_OK,
        )
