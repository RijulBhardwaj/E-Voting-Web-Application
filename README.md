<div align="center">

<table>
<tr>
<td width="170" align="center"><img src="assets/mascot.svg" width="140" alt="Cartoon ballot box with a ballot paper in the slot and a QR code badge on its front."></td>
<td>
<h1>VoteAbhi: QR-Code E-Voting Web App</h1>
<b>Create a contest, share a QR code, let people vote from any device.</b><br>
<b>Built with Django for the CodeINovact Hackathon.</b>
</td>
</tr>
</table>

<p align="center">
<a href="#quick-start"><img src="https://img.shields.io/badge/QUICK_START-RUN_IT-22C55E?style=for-the-badge&labelColor=0D1117" alt="QUICK START: RUN IT"></a>
<a href="#tests-and-ci"><img src="https://img.shields.io/badge/TESTS-36_PASSING-16A34A?style=for-the-badge&labelColor=0D1117" alt="TESTS: 36 PASSING"></a>
<img src="https://img.shields.io/badge/PYTHON-3.13-3776AB?style=for-the-badge&labelColor=0D1117" alt="PYTHON: 3.13">
<img src="https://img.shields.io/badge/STATUS-HACKATHON_PROTOTYPE-F97316?style=for-the-badge&labelColor=0D1117" alt="STATUS: HACKATHON PROTOTYPE">
<img src="https://img.shields.io/badge/STACK-DJANGO_%2B_QR-092E20?style=for-the-badge&labelColor=0D1117" alt="STACK: DJANGO + QR">
</p>
<p align="center">
<img src="https://img.shields.io/badge/Django-092E20?style=flat&logo=django&logoColor=white" alt="Django">
<img src="https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white" alt="SQLite">
<img src="https://img.shields.io/badge/Bootstrap-7952B3?style=flat&logo=bootstrap&logoColor=white" alt="Bootstrap">
<img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat&logo=javascript&logoColor=black" alt="JavaScript">
<img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=flat&logo=opencv&logoColor=white" alt="OpenCV">
<img src="https://img.shields.io/badge/boto3-FF9900?style=flat" alt="boto3">
</p>
<!-- LIVE_DEMO -->
<p align="center">
<a href="https://github.com/RijulBhardwaj/e-voting-web-application/actions/workflows/ci.yml"><img src="https://github.com/RijulBhardwaj/e-voting-web-application/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
<a href="https://render.com/deploy?repo=https://github.com/RijulBhardwaj/e-voting-web-application/tree/main"><img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render"></a>
</p>

<img src="https://readme-typing-svg.demolab.com/?font=Fira+Code&color=22C55E&background=0D1117&width=600&center=true&vCenter=true&lines=python+manage.py+test;python+manage.py+runserver" alt="Animated terminal line typing: python manage.py test ; python manage.py runserver">

<img src="assets/story.svg" width="100%" alt="Comic strip: a ballot box worries about slow paper ballots, builds Django sign-up, QR codes and contests, and ends with 36 passing Django tests.">

<p><a href="#features">Features</a> · <a href="#architecture">Architecture</a> · <a href="#quick-start">Quickstart</a> · <a href="#tests-and-ci">Results</a> · <a href="#roadmap">Roadmap</a></p>

<img src="assets/banner.svg" alt="E-Voting Web Application: register with email confirmation, create a contest, per-user QR code, join and verify. QR-verified voting with one vote per user, results after close." width="900">

</div>

## Overview

VoteAbhi lets anyone create a contest, share a code, and collect votes from any device. Voters register with a confirmed e-mail account, receive a per-contest QR voting pass, upload it to prove it is theirs, and cast exactly one vote. It was built with Django for the CodeINovact Hackathon, with the goal of making voting accessible to people who cannot easily travel to a polling place, needing nothing more than a device and a QR image.

## Screenshots

| Home | Contest list |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Contest list](docs/screenshots/contests.png) |
| **Voting pass QR** | **Results** |
| ![Voting pass](docs/screenshots/voting-pass.png) | ![Results](docs/screenshots/results.png) |

Captured from a local run with a throwaway demo database (demo accounts only).

## Features

- Email-confirmed registration with a custom user model (`accounts.CustomUser`) and a per-user QR code.
- Create a contest with optional open/close times; join it as a candidate with a code; vote; see results (`contests` app).
- Voting flow: log in, open `/contests/` (open, upcoming and closed contests), get a one-time voting pass QR at `/ticket/<contest id>/`, upload it at `/verify/<contest id>/`, then pick a candidate at `/vote/<contest id>/`. One vote per account per contest (database unique constraint plus a view check). Voting only works inside the open window.
- Results at `/results/<contest id>/`: visible to everyone after the contest closes, and to the creator at any time. Vote, Contest and Contestant are registered in the admin.
- Signed, expiring, single-use voting passes and per-user rate limiting on verify and vote (see the security model below).
- Bootstrap templates for login, register, confirm, contest and verify pages.
- Optional S3 media storage through `django-storages`.

Stack: Django 4.2, Python 3.13, SQLite locally or Postgres via `DATABASE_URL`, WhiteNoise, gunicorn, Bootstrap, JavaScript, `qrcode`, Pillow, OpenCV (QR decode), `django-storages` with `boto3`.

## Use cases

- **Student councils and clubs** running a quick election among confirmed members.
- **Hackathon and event judges** collecting audience votes by scanning or uploading a QR pass.
- **Teaching demo** of QR-based authentication, signed tokens and per-user rate limiting in Django.

Not for binding elections (see the limitations below).

## Architecture

```mermaid
flowchart LR
  V[Voter browser] --> D[Django views]
  D --> A[accounts: register, email confirm, login]
  D --> C[contests: create, join, verify]
  A --> Q[qrcode: per-user QR image]
  A --> M[SMTP confirmation email]
  C --> DB[(SQLite)]
  Q --> S[(Media: local or S3)]
```

## Quick start

```bash
pip install -r requirements.txt -r requirements-dev.txt
export DJANGO_DEBUG=1                 # local development; without it a DJANGO_SECRET_KEY is required
python manage.py migrate
python manage.py runserver            # http://127.0.0.1:8000
```

With no SMTP credentials the confirmation e-mail (containing the code) prints in the server console.

Pages: `/` home, `/account/register/`, `/account/login/`, `/verify/` (upload a QR image), `/create_contest/` and `/join_contest/` (login required), `/admin/`.

### Configuration (environment variables, see `.env.example`)

| Variable | Meaning |
|---|---|
| `DJANGO_DEBUG` | `1` for development. Default `0` (production mode: HTTPS redirect, secure cookies, HSTS). |
| `DJANGO_SECRET_KEY` | Required when `DJANGO_DEBUG` is not `1`. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts. `RENDER_EXTERNAL_HOSTNAME` is added automatically on Render. |
| `DATABASE_URL` | Any URL understood by `dj-database-url` (Postgres on Render). Default: local SQLite. |
| `DJANGO_SSL_REDIRECT` | Set `0` to test production mode over plain HTTP. |
| `EMAIL_HOST_USER`, `GMAIL_PASSWORD` | Enable real SMTP (otherwise e-mails print to the console). |
| `AWS_*`, `AWS_STORAGE_BUCKET_NAME` | Enable S3 storage for QR images. |

Pages: `/` home, `/account/register/`, `/account/login/`, `/verify/` (upload a QR image), `/create_contest/` and `/join_contest/` (login required), `/admin/`.

## Tests and CI

```bash
DJANGO_DEBUG=1 python manage.py test
ruff check .
```

The suite has 36 Django tests covering the registration, confirmation and login flow, wrong-code handling, contest creation and joining, the login guard, QR encode/decode and verify upload, unknown contest codes, dashboard privacy and the full voting flow. CI (`.github/workflows/ci.yml`, Python 3.13) runs the tests, ruff and `check --deploy` on every push and pull request.

## Deploy to Render (free tier)

1. Push this repo to GitHub and in Render choose **New > Blueprint**, pointing at the repo. `render.yaml` creates a free web service and a free Postgres database and generates `DJANGO_SECRET_KEY`.
2. The build runs `build.sh` (install, `collectstatic`, `migrate`); the service starts with gunicorn (`Procfile` is provided for other Procfile hosts).
3. Optional: set `EMAIL_HOST_USER` and `GMAIL_PASSWORD` in the dashboard so confirmation e-mails are really sent, then create an admin with `python manage.py createsuperuser` in the Render shell.

Caveats of the free tier: the web service sleeps after inactivity (slow first request), the free Postgres database is time-limited by Render, and the container disk is ephemeral, so generated QR images are lost on redeploy unless you configure S3 (`AWS_STORAGE_BUCKET_NAME`). Static files are served by WhiteNoise. `python manage.py check --deploy` is clean with production settings (it runs in CI).

## Limitations and security

- Registration still produces an account QR (`base64(email)`), but it is identification only and does not unlock voting.
- Voting uses a per-contest **voting pass**: a QR code holding a `django.core.signing.TimestampSigner` token (payload: user id, contest id, random nonce; HMAC with `SECRET_KEY` and a dedicated salt). On verify the server rejects a bad signature, an expired token (`VOTE_PASS_MAX_AGE`, default 900 s), a token for another user or another contest, and a reused nonce (nonces are stored in `UsedPassNonce`). A successful verify sets a per-contest session flag valid for 10 minutes, cleared after the vote.
- One vote per user per contest: database unique constraint (`one_vote_per_user_per_contest`) plus a view check. Votes outside the open/close window, or for a candidate of another contest, are rejected.
- `/verify/` and `/vote/` POSTs are rate limited per user (default 20 per 60 s, `RATE_LIMIT_MAX`, `RATE_LIMIT_WINDOW`) using Django's cache.
- Accounts need e-mail confirmation; production mode forces HTTPS, secure cookies and HSTS.

**Limitations (read before any real use):**

- The pass is a bearer token: whoever holds the file while it is valid and unused, and is logged in as that user, can use it; but it cannot be forged without `SECRET_KEY`, and the login session is still the main identity check. The pass is shown on a web page, so it adds replay and cross-contest protection rather than a second factor.
- The rate limiter uses the default per-process in-memory cache: limits are per worker and reset on restart. Configure a shared cache (Redis/Memcached/database) for multiple workers.
- Votes store the voter's user id, so the ballot is not secret: an administrator can see who voted for whom. There is no per-device limit (several accounts can vote several times), no audit log or receipt, and no recount or tamper-evidence.
- Confirmation codes come from Python's `random` (not `secrets`) and the confirm endpoint is not rate limited.
- No ballot secrecy, auditability or coercion resistance. This is a hackathon prototype, not suitable for binding elections.

### Credentials in git history

Earlier commits contained a Django SECRET_KEY, a Gmail address and AWS access keys in `settings.py`, plus committed SQLite databases with user rows. Settings now read from the environment and the databases are untracked, but the old values remain in git history: **rotate the AWS keys and the secret key**. There is no dataset; votes and accounts live in your own database, and there is no LICENSE file yet.

## Project structure

```text
manage.py
votenow/        settings, urls, wsgi, asgi
accounts/       CustomUser, e-mail confirmation, login, QR generation, migrations, templates
contests/       Contest, Contestant, voting views, tokens, rate limiting, migrations, templates
static/         css, js
docs/           screenshots
assets/         README mascot, banner and comic
render.yaml     Render blueprint (web service and Postgres)
build.sh        Render build script
Procfile        gunicorn start command for Procfile hosts
```

## Roadmap

- Secret ballots (separate voter eligibility from ballot records), per-device limits, an audit log and a contest discovery page.
- Add a LICENSE.

## Team

Rijul Bhardwaj (backend, security) and Aditti Gupta (frontend, UX).

<!-- ai-profile:start -->
## Author

Built by **Rijul Bhardwaj**, AI Engineer at Accion Labs (Bengaluru, India).

[Portfolio](https://personal-website.rijul-ec21.workers.dev/) · [GitHub](https://github.com/RijulBhardwaj) · [LinkedIn](https://www.linkedin.com/in/rijul-bhardwaj-22206629a)

To cite this project, use **Cite this repository** on the GitHub page (from `CITATION.cff`).
<!-- ai-profile:end -->
