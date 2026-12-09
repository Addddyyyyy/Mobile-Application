from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ExpiringTokenAuthentication(TokenAuthentication):
    """Token auth whose tokens expire after settings.TOKEN_TTL (expired-session handling)."""

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        if timezone.now() - token.created > settings.TOKEN_TTL:
            token.delete()
            raise AuthenticationFailed("Session expired. Please sign in again.")
        return user, token
