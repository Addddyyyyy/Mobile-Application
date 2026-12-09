# Project 5: Student Document Request System

This repository contains the Django/DRF backend and web portal, PostgreSQL schema/migrations, and Flutter mobile source for Project 5. The approved scope is request submission, verification, processing, tracking, and release recording only; this system does not generate or modify official academic records.

## Start here

Read the complete [Project 5 submission and installation guide](docs/PROJECT5_SUBMISSION_GUIDE.md). It covers:

- Required software and Windows setup for Django, PostgreSQL, Flutter, and Android.
- Database configuration, migration, demo seeding, and local server commands.
- Android emulator/phone connection and APK build.
- Approved scope, use-case model, system architecture, and data model.
- Current API endpoints, backend/API and Flutter checklists, and Django web pages.
- Git/source-control guidance, end-to-end acceptance demonstration, submission package, and rubric evidence.

## Repository layout

- `backend/` — Django project, accounts, document workflows, web portal, API, migrations, and tests.
- `mobile/` — Flutter application source and dependency manifest.
- `docs/` — design documents and the detailed submission guide.

## Quick local commands

From `backend/` with the virtual environment activated and `.env` configured for PostgreSQL:

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000
```

In another terminal, from `mobile/`:

```powershell
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
```

The Android platform directory is included. Do not treat SQLite as final submission evidence; the project brief requires PostgreSQL.
