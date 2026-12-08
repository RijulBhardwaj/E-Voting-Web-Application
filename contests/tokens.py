"""Signed, expiring, single-use voting passes (the content of the per-contest QR code)."""
import base64
import io
import secrets

import qrcode
from django.conf import settings
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

SALT = 'contests.vote-pass'


class PassError(Exception):
    """The pass cannot be used; str() is a message safe to show the user."""


def _signer():
    return TimestampSigner(salt=SALT)


def issue_pass(user, contest):
    payload = {'u': user.id, 'c': contest.id, 'n': secrets.token_hex(16)}
    return _signer().sign_object(payload, compress=True)


def check_pass(token, user, contest):
    """Validate signature, age, user and contest. Returns the nonce (caller must record it)."""
    max_age = getattr(settings, 'VOTE_PASS_MAX_AGE', 900)
    try:
        payload = _signer().unsign_object(token, max_age=max_age)
    except SignatureExpired:
        raise PassError('This voting pass has expired. Get a new one.')
    except BadSignature:
        raise PassError('This QR code is not a valid voting pass.')
    if not isinstance(payload, dict) or {'u', 'c', 'n'} - payload.keys():
        raise PassError('This QR code is not a valid voting pass.')
    if payload['u'] != user.id:
        raise PassError('This voting pass belongs to another account.')
    if payload['c'] != contest.id:
        raise PassError('This voting pass is for a different contest.')
    return payload['n']


def pass_png_data_uri(token):
    buf = io.BytesIO()
    qrcode.make(token).save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
