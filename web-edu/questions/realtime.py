import time
import jwt
from django.conf import settings

# Генерируем JWT-токен подключения к Centrifugo.
def make_connection_token(user):
    if user.is_authenticated:
        sub = str(user.pk)
    else:
        sub = ""

    claim = {
        "sub": sub,
        "exp": int(time.time()) + 3600
    }

    return jwt.encode(claim, settings.CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY, algorithm="HS256")