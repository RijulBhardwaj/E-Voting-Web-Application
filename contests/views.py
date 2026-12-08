
import time

import cv2 as cv
import numpy as np
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.utils import decode_data

from .forms import CreateContestForm, JoinContestForm, UploadQrcodeForm, VoteForm
from .models import *
from .ratelimit import rate_limit
from .tokens import PassError, check_pass, issue_pass, pass_png_data_uri


def home(request):
    context = {}
    return render(request,'contests/index.html', context)

VERIFY_TTL_SECONDS = 600


def _qr_text(uploaded):
    """Raw text of an uploaded QR image ('' if unreadable)."""
    npimg = np.frombuffer(uploaded.read(), np.uint8)
    im = cv.imdecode(npimg, cv.IMREAD_COLOR)
    if im is None:
        return ''
    # The Aruco-based detector is markedly more reliable than the classic one on dense codes.
    for detector in (cv.QRCodeDetectorAruco(), cv.QRCodeDetector()):
        text = detector.detectAndDecode(im)[0]
        if text:
            return text
    return ''


def _decode_qr_email(uploaded):
    """Return the e-mail encoded in an uploaded account QR image, or None if unreadable."""
    text = _qr_text(uploaded)
    try:
        return decode_data(text) if text else None
    except ValueError:  # bad base64 or non-ascii payload
        return None


@rate_limit('verify')
def verify(request, contest_id=None):
    """Upload a QR image. With a contest id, a matching QR for the logged-in user unlocks voting."""
    contest = get_object_or_404(Contest, id=contest_id) if contest_id else None
    if contest and not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    if request.method == 'POST':
        form = UploadQrcodeForm(request.POST, request.FILES)
        if form.is_valid():
            if contest is None:
                _decode_qr_email(request.FILES['qrcode'])
                return redirect('contest:home')
            try:
                nonce = check_pass(_qr_text(request.FILES['qrcode']), request.user, contest)
                try:
                    with transaction.atomic():
                        UsedPassNonce.objects.create(nonce=nonce, user=request.user, contest=contest)
                except IntegrityError:
                    raise PassError('This voting pass was already used. Get a new one.')
            except PassError as exc:
                messages.error(request, str(exc))
            else:
                verified = request.session.get('qr_verified', {})
                verified[str(contest.id)] = time.time()
                request.session['qr_verified'] = verified
                messages.success(request, 'QR code verified. You can now vote.')
                return redirect('contest:vote', contest_id=contest.id)
    else:
        form = UploadQrcodeForm()
    return render(request, 'contests/verify.html', {'form': form, 'contest': contest})


def _is_verified(request, contest):
    ts = request.session.get('qr_verified', {}).get(str(contest.id))
    return ts is not None and time.time() - ts <= VERIFY_TTL_SECONDS


@login_required
@rate_limit('vote')
def vote(request, contest_id):
    contest = get_object_or_404(Contest, id=contest_id)
    if Vote.objects.filter(user=request.user, contest=contest).exists():
        messages.info(request, 'You have already voted in this contest.')
        return render(request, 'contests/vote.html', {'contest': contest, 'already': True}, status=403 if request.method == 'POST' else 200)
    if not contest.is_open():
        messages.error(request, 'Voting is not open for this contest.')
        return render(request, 'contests/vote.html', {'contest': contest, 'closed': True}, status=403)
    if not _is_verified(request, contest):
        return redirect('contest:verify-contest', contest_id=contest.id)
    form = VoteForm(contest, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                Vote.objects.create(user=request.user, contest=contest, contestant=form.cleaned_data['contestant'])
        except IntegrityError:
            messages.info(request, 'You have already voted in this contest.')
            return render(request, 'contests/vote.html', {'contest': contest, 'already': True}, status=403)
        # The verification is single-use.
        verified = request.session.get('qr_verified', {})
        verified.pop(str(contest.id), None)
        request.session['qr_verified'] = verified
        messages.success(request, 'Your vote has been recorded.')
        return redirect('contest:home')
    return render(request, 'contests/vote.html', {'contest': contest, 'form': form})


@login_required
def results(request, contest_id):
    contest = get_object_or_404(Contest, id=contest_id)
    if not (contest.is_closed() or contest.organizer_id == request.user.id):
        return render(request, 'contests/results.html', {'contest': contest, 'hidden': True}, status=403)
    rows = contest.tally()
    return render(request, 'contests/results.html',
                  {'contest': contest, 'rows': rows, 'total': sum(v for _c, v in rows)})


@login_required
def contest(request):
    if request.method == 'POST':
        form= CreateContestForm(request.POST)
        if form.is_valid():
            contest = form.save(commit=False)
            contest.organizer = request.user
            contest.save()
            return redirect('account:dashboard', id=request.user.id)
    else:
        form = CreateContestForm()
        context = {'form':form}
        return render(request, 'contests/contest.html', context)

@login_required
def join_contest(request):
    if request.method == 'POST':
        form = JoinContestForm(request.POST)
        if form.is_valid():
            contest_code = form.cleaned_data['contest_code']
            manifesto = form.cleaned_data['manifesto']
            contest = Contest.objects.filter(contest_code=contest_code).first()
            if contest:
                Contestant.objects.create(user=request.user,contest=contest, name=request.user.name, manifesto=manifesto)
                messages.success(request, 'Joined Contest sucessfully')
                return redirect('account:dashboard', id=request.user.id)
            else:
                context = {'form':form}
                messages.error(request, 'Contest does not exist')
                return render(request, 'contests/join.html', context)
    else:
        form = JoinContestForm()
        context = {'form':form}
        return render(request, 'contests/join.html', context)


@login_required
def ticket(request, contest_id):
    """Issue a fresh signed voting pass (QR) for the logged-in user and this contest."""
    contest = get_object_or_404(Contest, id=contest_id)
    if contest.is_closed():
        messages.error(request, 'Voting has closed for this contest.')
        return redirect('contest:list')
    token = issue_pass(request.user, contest)
    return render(request, 'contests/ticket.html', {
        'contest': contest, 'qr': pass_png_data_uri(token),
        'minutes': getattr(settings, 'VOTE_PASS_MAX_AGE', 900) // 60})


@login_required
def contest_list(request):
    now = timezone.now()
    contests = Contest.objects.order_by('opens_at')
    groups = {'open': [], 'upcoming': [], 'closed': []}
    for c in contests:
        key = 'closed' if c.is_closed(now) else 'open' if c.is_open(now) else 'upcoming'
        groups[key].append(c)
    return render(request, 'contests/list.html', groups)
