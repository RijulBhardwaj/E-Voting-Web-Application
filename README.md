<div align="center">

<img src="assets/logo.svg" alt="logo" width="120" height="120">

# VoteAbhi: QR-Code E-Voting Web App

**Create a contest, share a QR code, let people vote from any device. Built with Django for the CodeINovact Hackathon.**

![Django](https://img.shields.io/badge/Django-3.1-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8-3776AB?logo=python&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-UI-7952B3?logo=bootstrap&logoColor=white)
![Status](https://img.shields.io/badge/status-hackathon%20prototype-orange)

<p><a href="#features">Features</a> · <a href="#architecture">Architecture</a> · <a href="#quickstart">Quickstart</a> · <a href="#results">Results</a> · <a href="#roadmap">Roadmap</a></p>

<img src="assets/banner.svg" alt="E-Voting Web Application: register with email confirmation, create a contest, per-user QR code, join and verify. Five Django tests pass; vote casting is not implemented." width="900">

</div>

## Features

- Email-confirmed registration with a custom user model (`accounts.CustomUser`) and a per-user QR code.
- Create a contest, join a contest, verify a voter via QR code (`contests` app).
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

Django 3.1.4, Python 3.8, SQLite, Bootstrap, JavaScript, `qrcode`, `django-storages` + `boto3`, Pillow, OpenCV (QR decode).

## Quickstart

Verified on Python 3.11 with Django 4.2 (a fresh virtualenv).

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py test        # 5 tests
python manage.py runserver   # http://127.0.0.1:8000
```

With no SMTP credentials the confirmation e-mail (containing the code) prints in the server console. Configuration is read from environment variables, see `.env.example`: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `EMAIL_HOST_USER`, `GMAIL_PASSWORD` (enables real SMTP), and `AWS_STORAGE_BUCKET_NAME` plus keys (enables S3 media storage).

Pages: `/` home, `/account/register/`, `/account/login/`, `/verify/` (upload a QR image), `/create_contest/` and `/join_contest/` (login required), `/admin/`.

## Project structure

```
manage.py
votenow/        settings, urls, wsgi, asgi
accounts/       CustomUser, e-mail confirmation, login, QR generation, migrations, templates
contests/       Contest, Contestant, create/join/verify views, migrations, templates
static/         css, js
```

## Results

No performance or accuracy measurements. Test suite: 5 Django tests pass (registration, confirmation and login flow, wrong-code handling, contest creation and joining, login guard).

## Roadmap

- Cast-vote flow: there is no Vote model or view (the `/verify/` page only decodes the QR and prints the e-mail), so voting itself is not implemented. Add a Vote model, one vote per voter per contest, and a tally page.
- Add tests, CI, and a free-tier demo deployment.
- Add a LICENSE.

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
