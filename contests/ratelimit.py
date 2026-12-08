"""Simple fixed-window rate limiter on Django's cache (per process with the default LocMemCache)."""
from functools import wraps

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse


def rate_limit(scope, methods=('POST',)):
    def deco(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if request.method in methods:
                ident = request.user.id if request.user.is_authenticated else request.META.get('REMOTE_ADDR', '?')
                key = f'rl:{scope}:{ident}'
                window = getattr(settings, 'RATE_LIMIT_WINDOW', 60)
                limit = getattr(settings, 'RATE_LIMIT_MAX', 20)
                cache.add(key, 0, window)
                try:
                    count = cache.incr(key)
                except ValueError:
                    cache.set(key, 1, window)
                    count = 1
                if count > limit:
                    return HttpResponse('Too many requests, try again later.', status=429, headers={'Retry-After': str(window)})
            return view(request, *args, **kwargs)
        return wrapper
    return deco
