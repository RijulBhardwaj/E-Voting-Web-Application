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
<a href="#quickstart"><img src="https://img.shields.io/badge/QUICK_START-RUN_IT-22C55E?style=for-the-badge&labelColor=0D1117" alt="QUICK START: RUN IT"></a>
<a href="#results"><img src="https://img.shields.io/badge/TESTS-36_PASSING-16A34A?style=for-the-badge&labelColor=0D1117" alt="TESTS: 36 PASSING"></a>
<img src="https://img.shields.io/badge/PYTHON-3.11_VERIFIED-3776AB?style=for-the-badge&labelColor=0D1117" alt="PYTHON: 3.11 VERIFIED">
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
<a href="https://github.com/RijulBhardwaj/e-voting-web-application/actions/workflows/ci.yml"><img src="https://github.com/RijulBhardwaj/e-voting-web-application/actions/workflows/ci.yml/badge.svg?branch=ccr-89469e25-qxfhkm" alt="CI"></a>
<a href="https://render.com/deploy?repo=https://github.com/RijulBhardwaj/e-voting-web-application/tree/ccr-89469e25-qxfhkm"><img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render"></a>
</p>

<img src="https://readme-typing-svg.demolab.com/?font=Fira+Code&color=22C55E&background=0D1117&width=600&center=true&vCenter=true&lines=python+manage.py+test;python+manage.py+runserver" alt="Animated terminal line typing: python manage.py test ; python manage.py runserver">

<img src="assets/story.svg" width="100%" alt="Comic strip: a ballot box worries about slow paper ballots, builds Django sign-up, QR codes and contests, and ends with five passing Django tests.">

<p><a href="#features">Features</a> · <a href="#architecture">Architecture</a> · <a href="#quickstart">Quickstart</a> · <a href="#results">Results</a> · <a href="#roadmap">Roadmap</a></p>

<img src="assets/banner.svg" alt="E-Voting Web Application: register with email confirmation, create a contest, per-user QR code, join and verify. QR-verified voting with one vote per user, results after close." width="900">

</div>

## 📰 News

- **2026-12-03**: Illustrated README: mascot, comic strip and badge grid.
- **2026-12-03**: README, env-based settings and 5 passing tests; caches and databases untracked (PR #1).
- **2023-08-26**: Hackathon code uploaded.


## Screenshots

| Home | Contest list |
|---|---|
| ![Home](docs/screenshots/home.png) | ![Contest list](docs/screenshots/contests.png) |
| **Voting pass QR** | **Results** |
| ![Voting pass](docs/screenshots/voting-pass.png) | ![Results](docs/screenshots/results.png) |

Captured from a local run with a throwaway demo database (demo accounts only).

## Who it's for

Student councils, clubs and hackathon judges who want a quick QR-based vote among confirmed accounts. Not for binding elections (see the limitations below).

## Quick start

```bash
pip install -r requirements.txt -r requirements-dev.txt
DJANGO_DEBUG=1 python manage.py migrate
DJANGO_DEBUG=1 python manage.py runserver
```

## Tests

`DJANGO_DEBUG=1 python manage.py test` runs 36 tests (all passing locally); `ruff check .` is clean. CI runs both on every push and pull request.

## Features

- Email-confirmed registration with a custom user model (`accounts.CustomUser`) and a per-user QR code.
- Create a contest with optional open/close times; join it as a candidate with a code; vote; see results (`contests` app).
- Voting flow: log in, open `/contests/` (open, upcoming and closed contests), get a one-time voting pass QR at `/ticket/<contest id>/`, upload it at `/verify/<contest id>/`, then pick a candidate at `/vote/<contest id>/`. One vote per account per contest (database unique constraint plus a view check). Voting only works inside the open window.
- Results at `/results/<contest id>/`: visible to everyone after the contest closes, and to the creator at any time. Vote, Contest and Contestant are registered in the admin.
- Bootstrap templates for login, register, confirm, contest and verify pages.
- Optional S3 media storage through `django-storages`.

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

## Tech stack

Django 4.2, Python 3.13, SQLite (local) or Postgres via `DATABASE_URL`, WhiteNoise, gunicorn, Bootstrap, JavaScript, `qrcode`, `django-storages` + `boto3`, Pillow, OpenCV (QR decode).

## Run locally (details)

Verified on Python 3.13 with Django 4.2.

```bash
pip install -r requirements.txt -r requirements-dev.txt
export DJANGO_DEBUG=1                 # local development; without it a DJANGO_SECRET_KEY is required
python manage.py migrate
python manage.py test                 # 36 tests
ruff check .
python manage.py runserver            # http://127.0.0.1:8000
```

With no SMTP credentials the confirmation e-mail (containing the code) prints in the server console.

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

## Deploy to Render (free tier)

1. Push this repo to GitHub and in Render choose **New > Blueprint**, pointing at the repo. `render.yaml` creates a free web service and a free Postgres database and generates `DJANGO_SECRET_KEY`.
2. The build runs `build.sh` (install, `collectstatic`, `migrate`); the service starts with gunicorn (`Procfile` is provided for other Procfile hosts).
3. Optional: set `EMAIL_HOST_USER` and `GMAIL_PASSWORD` in the dashboard so confirmation e-mails are really sent, then create an admin with `python manage.py createsuperuser` in the Render shell.

Caveats of the free tier: the web service sleeps after inactivity (slow first request), the free Postgres database is time-limited by Render, and the container disk is ephemeral, so generated QR images are lost on redeploy unless you configure S3 (`AWS_STORAGE_BUCKET_NAME`). Static files are served by WhiteNoise. `python manage.py check --deploy` is clean with production settings (it runs in CI).

## Limitations and security model of the QR code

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

## Project structure

```
manage.py
votenow/        settings, urls, wsgi, asgi
accounts/       CustomUser, e-mail confirmation, login, QR generation, migrations, templates
contests/       Contest, Contestant, create/join/verify views, migrations, templates
static/         css, js
```

## Metrics

No performance or accuracy measurements. Test suite: 36 Django tests pass (including the voting flow) (registration, confirmation and login flow, wrong-code handling, contest creation and joining, login guard, QR encode/decode and verify upload, unknown contest code, dashboard privacy).

## Roadmap

- Secret ballots (separate voter-eligibility from ballot records), signed or one-time QR tokens, per-device limits, audit log, contest listing/discovery page.
- Add a LICENSE.

## Data & licences

No datasets. Votes and accounts live in your own database (SQLite or Postgres); no LICENSE file yet.

## Security note

Earlier commits contained a Django SECRET_KEY, a Gmail address and AWS access keys in `settings.py`, plus committed SQLite databases with user rows. Settings now read from the environment and the databases are untracked, but the old values remain in git history: **rotate the AWS keys and the secret key**.

## Team

Rijul Bhardwaj (backend, security) and Aditti Gupta (frontend, UX).

---

<details><summary>Original project write-up</summary>

VoteAbhi: QR Code-Powered E-Voting Web App

**Introduction:**
VoteAbhi presents a paradigm shift in voting systems with its innovative QR code-based web app. This platform empowers users to effortlessly create, participate, and cast votes through QR code scanning. By prioritizing user-friendliness, VoteAbhi makes voting accessible to individuals of all technical backgrounds. The only prerequisite is owning a device equipped with a QR code reader, ensuring simplicity and inclusivity.

**Motivation:**
VoteAbhi emerged as a response to the CodeINovact Hackathon challenge. Amid brainstorming for impactful ideas, a collaborator proposed the concept of crafting an e-voting system, leading to the birth of this transformative project.

**Framework:**
Built on the robust Django Web Framework and driven by Python's prowess, VoteAbhi boasts a sturdy backend architecture. Complementing this, the Bootstrap framework brings responsive design to the forefront, while JavaScript and CSS enhance interaction and visual aesthetics.

**Objective:**
Beyond skill enhancement, VoteAbhi's primary goal is to democratize participation. The app aims to bridge geographical barriers, catering to users residing abroad and those facing travel or mobility constraints. This endeavor signifies a stride towards fostering universal engagement.

**In a Nutshell:**
VoteAbhi stands as a testament to innovation and accessibility synergy. By harnessing QR codes, the app introduces an intuitive voting experience, fostering engagement and equality. Empowered by Django, elevated by Bootstrap, and animated by JavaScript, VoteAbhi signifies a practical solution with far-reaching implications.

**Team Members:**
Our dynamic team consists of Rijul Bhardwaj and Aditti Gupta. Rijul brings his expertise in backend development and security, while Aditti specializes in frontend design and user experience. Together, we synergize our skills to create innovative solutions that address real-world challenges.

**Project Overview:**
In response to the ever-evolving landscape of voting systems, we embarked on a transformative journey to develop an E-voting Web app. Leveraging the concept akin to QR code-based crypto wallet transactions, our application offers a secure and convenient way to cast votes electronically. This modernized approach to voting aims to streamline the voting process, enhance accessibility, and ensure the integrity of elections.

**Key Features:**
Our E-voting Web app facilitates the casting and counting of votes through electronic means. We offer both in-person and remote e-voting options. With the former, voters can conveniently cast their votes using secure QR codes generated on-site. For remote voting, also known as i-voting, citizens can electronically submit their votes to the election authorities from any location. Our emphasis on security measures, robust backend architecture, and user-friendly interface ensures a seamless experience for all voters.

**Impact:**
Our project seeks to revolutionize the democratic process by introducing a technologically advanced and accessible voting system. By eliminating geographical limitations and reducing the need for physical polling stations, we aim to increase voter turnout. Additionally, our focus on data security and encryption ensures the authenticity and confidentiality of each vote cast, bolstering voter trust in the system.

**Challenges Overcome:**
Developing the E-voting Web app posed several challenges. Ensuring end-to-end security and preventing unauthorized access were primary concerns. We meticulously designed authentication mechanisms and integrated encryption protocols to safeguard the voting process. Furthermore, creating a user-friendly interface that caters to both tech-savvy and non-technical voters required thoughtful design iterations.

**Project Demo:**
For a visual walkthrough of our E-voting Web app, you can access our project demo at [Demo Link](demo-url).

**CodeINovact Hackathon:**
We are proud to present our project, developed under the esteemed CodeINovact Hackathon. This platform provided us with the opportunity to channel our creativity, technical expertise, and teamwork towards a solution that could potentially reshape the future of elections.

With the E-voting Web app, we envision a democratic process that is not only efficient and secure but also accessible to citizens regardless of their geographic location. As we continue to refine and expand our project, we remain committed to innovating in ways that contribute positively to society.

**Summary:**
Our project introduces an inventive e-voting authentication system that merges QR-codes and visual cryptography. Our central objective is to enhance user accessibility, particularly for those with limited technical proficiency. The only prerequisite is a device equipped with a QR-code reader, commonly a smartphone. This method revolves around visual cryptography, where QR-codes encode e-voting authentication codes, which are subsequently encrypted into shadow transparencies. Individually, these transparencies hold no information, but when combined, they unveil the secret password.

Consider a global scenario, such as a national election in the United States. Traditionally, voters must authenticate themselves at designated polling stations to cast their votes. Following the close of polling sites, manual vote tabulation occurs, consuming significant time and resources. Responding to this, electronic voting systems, particularly those online, have gained traction. Authentication in this context hinges on QR-codes, eliminating the need for technical expertise. The use of a QR-code reader, often integrated into smartphones or tablets, facilitates login to the voting platform, resulting in an intuitive and user-friendly process.

**Installation:**
To begin installation git clone repo into preferred directory https://github.com/RijulBhardwaj/Mein-Fuhrer

git clone 
Install required packages for the webapp

pip install -r requirements.txt
Make migrations and Migrate
python manage.py makemigrations 

# Once the migration is done we migrate

python manage.py migrate
Running the server
python manage.py runserver


</details>
