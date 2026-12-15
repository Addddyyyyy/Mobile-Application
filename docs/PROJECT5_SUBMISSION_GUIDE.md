# Project 5 Submission and Installation Guide

**Project:** Student Document Request, Processing, and Release Management System  
**Required stack:** Django, Django REST Framework (DRF), Flutter for Android, and PostgreSQL.

This guide follows the Project 5 brief in `capstone-projects-finals (1).pdf`. It describes the implementation in this repository and the steps/evidence still needed to prepare a complete capstone submission. The application manages document requests only: it does not create, edit, or certify official academic records.

## 1. Approved scope

### Problem

Students need a reliable way to request academic documents and check their progress. Records personnel need a controlled queue to check submitted requirements, process requests, assign work, record releases, and review workload.

### Objectives

1. Submit and track academic document requests electronically.
2. Provide authenticated APIs for request submission, validation, workflow actions, and reporting.
3. Let students see the document catalog, submit attachments, and follow request status in Flutter.
4. Apply role/object permissions, staff assignment, workflow rules, and auditable history.
5. Record release details and provide request-volume and turnaround summaries.

### Included functionality

- Student, records personnel, and administrator accounts and role permissions.
- Document catalog with requirements, guidelines, fees, processing estimates, and release instructions.
- Request submission with document type, copies, purpose, and supporting files.
- Unique request number, submission/update timestamps, request status, and status history.
- Verification, rejection with reason, staff assignment, processing, ready-for-release, and release recording.
- In-app notifications, request tracking, staff dashboard, reports, and CSV export.
- Django web portal, DRF API, OpenAPI/Swagger, and Flutter Android client.

### Explicitly out of scope

- Generating, editing, or changing grades, transcripts, enrollment records, clearances, or other official academic records.
- Replacing the Registrar/Student Information System as the authoritative academic-record source.
- Payment processing, online payment confirmation, or fee collection.
- Push notifications, unless added as a separately approved extension. The current system uses in-app notifications.
- Offline-first operation. PostgreSQL is the required database for this project; SQLite is only a local development fallback.

## 2. What is in this repository

| Component | Location | Purpose |
|---|---|---|
| Django project/configuration | `backend/config/` | Settings, root URLs, WSGI |
| Accounts | `backend/accounts/` | Custom user, roles, authentication, serializers, permissions |
| Requests and workflow | `backend/documents/` | Models, validation, services, API, web portal, migrations, tests |
| Django templates | `backend/templates/` | Records-office pages and login |
| Flutter application source | `mobile/lib/` | API client, secure-token provider, student/staff screens |
| Flutter dependencies | `mobile/pubspec.yaml` | Dart package declarations |
| Database migrations | `backend/accounts/migrations/`, `backend/documents/migrations/` | Repeatable schema changes |
| Demo data | `backend/documents/management/commands/seed_demo.py` | Non-sensitive sample catalog and accounts |
| Design documents | `docs/` | Architecture, schema, use cases, and test evidence |

The Android source platform directory (`mobile/android/`) is included. Do not mark the APK/deployment checklist complete until an APK has actually been built and tested.

## 3. What to install

Install these on the development computer:

1. **Python 3.11** (recommended for the pinned Django 5.1 dependency set) and pip.
2. **PostgreSQL** (server) and optionally pgAdmin. PostgreSQL is mandatory for the submitted/deployed system.
3. **Flutter stable SDK** and its bundled Dart SDK.
4. **Android Studio**, including Android SDK, Android SDK Platform-Tools, command-line tools, and an Android emulator image; alternatively, use a physical Android device with USB debugging enabled.
5. **Git**.
6. **VS Code** (optional) with Python, Pylance, Flutter, and Dart extensions.

Verify installation in PowerShell:

```powershell
py --version
python -m pip --version
psql --version
flutter --version
flutter doctor -v
git --version
```

Resolve Flutter Doctor issues for Android toolchains and accept Android SDK licenses before attempting to build:

```powershell
flutter doctor --android-licenses
```

## 4. Backend installation and PostgreSQL setup (Windows)

Open PowerShell in the repository root, then:

```powershell
Set-Location .\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, either allow local activation for the current user or invoke the environment directly:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Create a PostgreSQL role and database. You can run equivalent SQL in pgAdmin Query Tool, or use `psql` as a PostgreSQL administrator:

```sql
CREATE ROLE docrequest_user LOGIN PASSWORD 'use-a-local-development-password';
CREATE DATABASE docrequest OWNER docrequest_user;
```

Edit `backend/.env` for PostgreSQL. Do not commit this file or use the sample password in a deployment:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-long-random-local-secret
DJANGO_DEBUG=1
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,10.0.2.2
DB_ENGINE=django.db.backends.postgresql
DB_NAME=docrequest
DB_USER=docrequest_user
DB_PASSWORD=use-the-password-you-created
DB_HOST=127.0.0.1
DB_PORT=5432
TIME_ZONE=Asia/Manila
CORS_ALLOWED_ORIGINS=
```

For a physical phone, add the development computer's LAN IP to `DJANGO_ALLOWED_HOSTS`, and bind the development server to all interfaces in the run command below. Android native apps do not use browser CORS, but the setting is available if a browser client is added.

Initialize the database and create sample records:

```powershell
python manage.py check
python manage.py migrate
python manage.py seed_demo
```

The repository already includes initial migrations. Do not run `makemigrations` as routine setup. When models are intentionally changed, generate a migration, review it, commit it, and verify a fresh database can apply it:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
```

Run the backend:

```powershell
python manage.py runserver 0.0.0.0:8000
```

Local links:

- Web portal: `http://127.0.0.1:8000/`
- Login: `http://127.0.0.1:8000/login/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`
- Django admin: `http://127.0.0.1:8000/django-admin/`

Demo accounts created by `seed_demo` (development only):

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `admin12345` |
| Records personnel | `records1` | `records12345` |
| Student | `student1` | `student12345` |

Change/remove demo credentials before exposing any server outside the development machine. Create real staff/admin accounts through the Django admin or a management command; public registration is student-only.

### SQLite quick check (not final acceptance)

The settings support SQLite when `DB_ENGINE=django.db.backends.sqlite3` is selected. It can be useful for a local smoke test if PostgreSQL is unavailable, but it does not satisfy the required PostgreSQL database evidence or PostgreSQL concurrency behavior. Switch back to PostgreSQL before integration testing and demonstration.

### Deploy the backend to Vercel

Vercel hosts the Django backend and web portal; the Flutter Android app is built and distributed separately. Import this repository into Vercel and set **Root Directory** to `backend` so Vercel finds `manage.py`, `requirements.txt`, and the Django WSGI entrypoint. Vercel detects Django and collects static assets during the build.

Configure these Vercel environment variables for every environment you deploy:

```dotenv
DJANGO_SECRET_KEY=<a unique, randomly generated secret>
DJANGO_DEBUG=0
DJANGO_ALLOWED_HOSTS=.vercel.app,your-custom-domain.example
CSRF_TRUSTED_ORIGINS=https://*.vercel.app,https://your-custom-domain.example
DATABASE_URL=<PostgreSQL connection URL from a hosted database provider>
```

Use a hosted PostgreSQL service rather than SQLite or a database on localhost. Vercel's function filesystem is temporary, so uploaded attachments saved to local disk are not guaranteed to persist; configure a persistent file-storage service before relying on document uploads in production.

After adding the environment variables, run `python manage.py migrate` from `backend/` against the hosted database before using the deployment. Set `CORS_ALLOWED_ORIGINS` to the web frontend's origin only if the Flutter web or another browser-based client calls this API; native Android requests do not use browser CORS.

## 5. Flutter and Android setup

From the repository root:

```powershell
Set-Location .\mobile
flutter pub get
```

The Android manifest includes the internet permission. Debug builds allow cleartext HTTP for local development; release builds must use HTTPS. Do not enable cleartext traffic in release builds.

Start the backend before launching the app. Choose the correct base URL:

| Target | API base URL |
|---|---|
| Android emulator | `http://10.0.2.2:8000` |
| Physical phone on same Wi-Fi | `http://<computer-LAN-IP>:8000` |
| Deployed server | `https://<your-domain>` |

Run on an emulator:

```powershell
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
```

Run on a physical phone (replace the IP):

```powershell
flutter run --dart-define=API_BASE_URL=http://192.168.1.20:8000
```

For a phone connection, ensure the phone and computer are on the same network, the server runs with `0.0.0.0:8000`, and the computer firewall permits inbound port 8000 for the private network.

Useful validation/build commands:

```powershell
flutter analyze
flutter test
flutter build apk --release --dart-define=API_BASE_URL=https://your-deployed-host
```

The expected release APK is `mobile/build/app/outputs/flutter-apk/app-release.apk`. Install and test that APK on a physical Android device against the deployed HTTPS backend before checking off the release evidence.

## 6. System architecture

```mermaid
flowchart LR
    Student[Student using Flutter]
    Staff[Records staff using browser]
    Admin[Administrator]
    Mobile[Flutter Android app]
    Web[Django template web portal]
    API[DRF API and token authentication]
    Services[Validation and workflow services]
    DB[(PostgreSQL)]
    Files[(Private attachment storage)]
    Schema[OpenAPI and Swagger]

    Student --> Mobile
    Mobile -->|HTTPS / JSON / multipart| API
    Staff --> Web
    Admin --> Web
    Admin -->|Django admin| Web
    Web --> Services
    API --> Services
    Services --> DB
    Services --> Files
    Schema --> API
```

The Flutter app sends authenticated requests to DRF. The same business rules are used by the API and records-office web portal. Django persists request/workflow data in PostgreSQL. Attachments are stored privately and downloaded through permission-checked views; they must not be exposed as public media URLs.

## 7. Use-case model

```mermaid
flowchart LR
    Student([Student])
    Records([Records personnel])
    Admin([Administrator])

    subgraph System[Student Document Request System]
        Register([Register student account])
        Login([Sign in and manage profile])
        Catalog([Browse document types and requirements])
        Submit([Submit request and attachments])
        Track([Track own request and history])
        Notify([View and mark notifications])
        Review([Review request completeness])
        Assign([Assign request to staff])
        Process([Update request status])
        Release([Record document release])
        Report([View dashboard and reports])
        Manage([Manage catalog, users, and Django admin])
    end

    Student --> Register
    Student --> Login
    Student --> Catalog
    Student --> Submit
    Student --> Track
    Student --> Notify
    Records --> Login
    Records --> Review
    Records --> Assign
    Records --> Process
    Records --> Release
    Records --> Report
    Admin --> Login
    Admin --> Review
    Admin --> Assign
    Admin --> Process
    Admin --> Release
    Admin --> Report
    Admin --> Manage
```

### Essential use-case descriptions

| Use case | Primary actor | Preconditions and outcome |
|---|---|---|
| Register/sign in | Student | A student may self-register; valid credentials return a token and authenticated profile. |
| Browse catalog | Student | Active document types, required documents, fee, guidance, and release instructions are displayed. |
| Submit request | Student | An authenticated student submits an active type, 1–10 copies, purpose, and optional validated attachments. The system assigns a unique request number and records submission history. |
| Track request | Student | The student sees only their own request, status, timestamps, attachments, release instructions, and history. |
| Review and verify | Records personnel / administrator | Staff inspect the request and attachments, then advance it only through an allowed transition or reject it with a reason. |
| Assign request | Records personnel / administrator | Records personnel can assign eligible work to themselves; administrators can assign to authorized staff. Assignment is audited. |
| Process and release | Records personnel / administrator | Staff process an eligible request; release requires recipient and delivery method and stores a release record. |
| View reports | Records personnel / administrator | Authorized staff see counts, status totals, document-type volume, and turnaround summaries. |
| Manage records-office data | Administrator | An administrator uses Django admin to manage staff and catalog records. Student public registration cannot grant staff/admin roles. |

## 8. Data model and integrity

The principal entities and relationships:

```mermaid
erDiagram
    USER ||--o{ DOCUMENT_REQUEST : submits
    USER ||--o{ DOCUMENT_REQUEST : assigned_to
    DOCUMENT_TYPE ||--o{ DOCUMENT_REQUEST : requested_as
    DOCUMENT_REQUEST ||--o{ ATTACHMENT : has
    USER ||--o{ ATTACHMENT : uploads
    DOCUMENT_REQUEST ||--o{ STATUS_HISTORY : records
    USER ||--o{ STATUS_HISTORY : acts
    DOCUMENT_REQUEST ||--o| RELEASE_RECORD : release
    USER ||--o{ RELEASE_RECORD : releases
    USER ||--o{ NOTIFICATION : receives
    DOCUMENT_REQUEST ||--o{ NOTIFICATION : concerns
```

| Entity | Important fields and integrity rules |
|---|---|
| User | Unique username; role is student, records, or admin; optional unique student ID; password stored as a Django hash. |
| DocumentType | Unique name; requirements, guidelines, release instructions, fee, processing estimate, active flag. |
| DocumentRequest | Unique generated request number; student and document-type foreign keys; copies constrained to 1–10; indexed status and creation time; staff assignment nullable; rejection reason. |
| Attachment | Request foreign key; private storage path; original name, content type, size, uploader, timestamp. |
| StatusHistory | Request, from/to status, actor, note, timestamp; used as an audit trail. |
| ReleaseRecord | One-to-one with request; release date, recipient, delivery method, releasing staff member, note. |
| Notification | Recipient, optional request, message, read state, timestamp. |

Database schema and migration source: `backend/accounts/migrations/` and `backend/documents/migrations/`. Workflow-changing operations use transaction handling and lock the request row before applying transitions.

## 9. API endpoint reference

Base prefix: `/api/`  
Authentication: `Authorization: Token <token>`  
Public endpoints: student registration, login, and active document catalog. All other API resources require authentication and apply role/object permissions.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register/` | Public | Create a student account; submitted role values cannot grant staff access. |
| POST | `/api/auth/login/` | Public | Authenticate username/password and issue a token. |
| POST | `/api/auth/logout/` | Authenticated | Revoke the current user's token. |
| GET, PATCH | `/api/auth/me/` | Authenticated | View/update the caller's permitted profile fields. |
| GET | `/api/auth/staff/` | Staff | List active records/admin staff for assignment. |
| GET | `/api/document-types/` | Public | List active catalog entries with requirements and instructions. |
| GET | `/api/document-types/{id}/` | Public | Retrieve one active catalog entry. |
| GET | `/api/requests/` | Authenticated | List own requests (student) or staff-visible requests. Supports status, document type, assigned-to-me, search, ordering, and pagination. |
| POST | `/api/requests/` | Student | Multipart request submission. Fields: `document_type`, `copies`, `purpose`; repeat `attachments` for files. |
| GET | `/api/requests/{id}/` | Owner or staff | Retrieve detail, attachment links, history, release data, and allowed transitions. |
| POST | `/api/requests/{id}/attachments/` | Owner student | Add validated files while the request is submitted/under verification. |
| POST | `/api/requests/{id}/transition/` | Staff | Change to an allowed non-release status with `{ "status": "...", "note": "..." }`. Rejection requires a reason. |
| POST | `/api/requests/{id}/assign/` | Staff | Assign using `{ "assignee": <user-id> }`; staff/admin assignment restrictions apply. |
| POST | `/api/requests/{id}/release/` | Staff | Record release using `recipient_name`, `delivery_method`, and optional `note`. |
| GET | `/api/requests/{id}/history/` | Owner or staff | Retrieve the request audit history. |
| GET | `/api/attachments/{id}/download/` | Owner or staff | Download a private attachment after access validation. |
| GET | `/api/notifications/` | Authenticated | List only the caller's notifications. |
| POST | `/api/notifications/{id}/read/` | Authenticated | Mark one owned notification as read. |
| POST | `/api/notifications/read-all/` | Authenticated | Mark all caller notifications as read. |
| GET | `/api/reports/summary/` | Staff | Return authorized summary metrics. |
| GET | `/api/schema/` | Browser/API | OpenAPI schema. |
| GET | `/api/docs/` | Browser | Swagger UI for interactive API documentation. |

`document_type` must be active. Attachments are limited and validated by server-side rules; client validation is not a security boundary. Request list responses are paginated. Standard API errors use an `error` envelope.

Example request creation (replace the token, type ID, and file path):

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/requests/" `
  -H "Authorization: Token <student-token>" `
  -F "document_type=1" `
  -F "copies=2" `
  -F "purpose=Employment application" `
  -F "attachments=@C:\path\to\supporting-document.pdf"
```

## 10. Backend and API checklist

Use this as evaluator evidence, not as an unchecked claim. Record a test result, screenshot, or command output for each item.

| Checklist item from the brief | Implementation/evidence to show |
|---|---|
| Django project organized into appropriate applications | `config`, `accounts`, and `documents`; show source tree. |
| PostgreSQL models, relationships, constraints, repeatable migrations | Model files and committed migrations; run `python manage.py migrate` on a fresh PostgreSQL database and `makemigrations --check --dry-run`. |
| DRF endpoints for core operations and workflows | Swagger routes and endpoint table above; demonstrate create/list/detail and workflow actions. |
| Server-side authentication and role/object permissions | Expiring token authentication, role permissions, request queryset isolation, protected attachment downloads; demonstrate student/staff/admin access. |
| Serializer validation and appropriate HTTP codes | Show successful 201 creation and 200 reads/actions plus invalid 400, unauthenticated 401, forbidden 403, and owner-isolation 404 cases. |
| Pagination, search/filter, consistent API errors | Request list pagination/search/filter in Swagger; show the API error envelope for invalid input. |
| OpenAPI documentation with sample requests/responses | Open `/api/docs/`, authorize a token, run a permitted request, and save screenshots/exported schema. |
| Valid/invalid and permission tests | Run `python manage.py test`; preserve full output and add manual PostgreSQL integration evidence. |

The document catalog is intentionally read-only through DRF; catalog administration is done in the Django admin/web administration surface.

## 11. Flutter mobile checklist

| Checklist item from the brief | How to verify and preserve evidence |
|---|---|
| Android app installs/runs | Generate Android platform files, run on emulator/phone, install release APK on a physical device. Save device/installation evidence. |
| Login/logout and protected API requests | Sign in as student/staff; verify token-backed requests; sign out and verify protected calls require login. |
| Role-appropriate screens/navigation | Student sees request creation, own request tracking, updates, profile; staff sees queue and permitted workflow actions. |
| Real API data and API-backed create/update | Show a catalog fetched from DRF and a persisted request/status fetched back from DRF. |
| Input validation/loading/empty/offline/error states | Test invalid form, loading, empty lists, disconnected server, invalid credentials, and server validation feedback. |
| Secure credential storage and expired session | Token is stored with `flutter_secure_storage`; verify logout and expiry/401 behavior. |
| Readable across common Android sizes | Capture screenshots on at least a compact and a larger emulator/device; verify forms and request details scroll correctly. |
| Release APK uses deployed backend | Build with HTTPS `API_BASE_URL`, install on phone, and complete request-to-release workflow against the deployment. |

Commands:

```powershell
flutter analyze
flutter test
flutter build apk --release --dart-define=API_BASE_URL=https://your-host
```

If tests or analysis are not available in the current Flutter environment, state that explicitly in the test records; do not report an unrun build as passing.

## 12. Django web portal

Demonstrate the records-office web pages:

- `/login/` — staff login.
- `/` — staff dashboard and queue summary.
- `/requests/` — searchable/filterable request queue.
- `/requests/{id}/` — request details, attachments, assignment, workflow, and release actions.
- `/reports/` and `/reports/export.csv` — processing summaries and CSV export.
- `/django-admin/` — administrative user/catalog management.

The web portal uses Django session authentication. Students use the Flutter app/API and do not have access to staff pages.

## 13. Git and source control

The Git repository should contain the complete backend, templates, migrations, Flutter source/platform files, design docs, requirements, and setup instructions. Keep local secrets and generated/runtime data out of Git.

The existing root `.gitignore` excludes `.env`, Python caches, private media, static build output, and Flutter build output. Before the first commit, also ensure the local SQLite database is ignored; it is a development artifact, not the submitted PostgreSQL database:

```gitignore
backend/db.sqlite3
```

If this folder is not already a Git repository, initialize and inspect it:

```powershell
git init
git status --short
```

Commit source, migrations, documentation, and dependency manifests:

```powershell
git add .gitignore README.md GUIDE.md docs backend mobile
git status --short
git commit -m "Prepare Project 5 submission"
```

Do not commit `.env`, database dumps with real personal data, uploaded documents, passwords, signing keys, or release secrets. Keep `pubspec.lock` if Flutter generates it, and commit the generated `mobile/android/` project files required to build the app.

## 14. End-to-end acceptance demonstration

This is the mandatory cross-component transaction from the brief. Use fictional/demo data only.

1. Start PostgreSQL, migrate, seed demo data, and run Django on `0.0.0.0:8000`.
2. Open the Flutter app on an Android device. Sign in as `student1`.
3. Browse the catalog, create a request (for example, Certificate of Grades, two copies, valid purpose, and an allowed sample PDF), then submit.
4. Show the successful API response in Swagger or the persisted request in Django admin/PostgreSQL. Record its request number.
5. Sign in to the Django web portal as `records1`. Open the matching request, assign it to the staff member if needed, start verification, move it to processing, and mark it ready for release.
6. Record the release with recipient and delivery method. Confirm release history and notifications were created.
7. Return to Flutter as the student and refresh. Show the same request number, updated `Released` status, release information, and history/notification.
8. Demonstrate a rejection on a second request, including the required rejection reason.
9. Demonstrate security: a student cannot view another student's request/download their attachment; a student cannot perform staff workflow actions; unauthenticated API requests are rejected.
10. Show Swagger, the staff dashboard/reports, test output, and the installed release APK connected to the deployed HTTPS backend.

Keep a record sheet with date, test account roles, request number, environment, expected/actual result, and screenshot/video filenames. Never show real student data in demonstration evidence.

## 15. Final submission package

| Deliverable | Minimum acceptance evidence |
|---|---|
| Capstone manuscript | Problem, objectives, approved scope/limitations, design, implementation, testing, results, and conclusions. |
| Backend/web source | Django source, templates, `requirements.txt`, safe `.env.example`, and installation guide. |
| API implementation | Working DRF endpoints, OpenAPI/Swagger, endpoint reference, and API test results. |
| Flutter source and APK | Complete Dart source, Android platform files, installable release APK, and phone test evidence. |
| Database | PostgreSQL models, relationships, constraints, migrations, and non-sensitive demo data. Do not submit a live database with personal records. |
| Design documents | Approved scope, use-case model/descriptions, architecture diagram, ERD/data dictionary, wireframes, and endpoint reference. |
| Test records | Functional, invalid-input, integration, and authorization results; record failed tests and their resolution. |
| Deployment | Accessible backend using PostgreSQL/HTTPS and verified phone-to-server connection. |
| Git repository | Complete source history, README/setup instructions, migrations, and no committed secrets/data. |
| Demonstration | Complete Flutter → DRF → PostgreSQL → Django web workflow → Flutter status refresh. |

## 16. Rubric-aligned evidence plan

| Rubric criterion | Weight | Evidence to prepare |
|---|---:|---|
| Functional completeness | 25% | Show student submission/tracking, validation/rejection, assignment, status workflow, release, history, notifications, and reports. |
| Backend and API implementation | 20% | Show model/migration design, Swagger calls, authentication, server-side role/object checks, validation, and response codes. |
| Flutter mobile application | 20% | Show installed Android app, actual API data, student/staff flows, input validation, offline/error feedback, and usability. |
| Database design and integrity | 10% | Show ERD, foreign keys, unique request number, copies constraint, release one-to-one relationship, migrations, and transactional workflow. |
| Testing and software quality | 10% | Provide repeatable test command/output, valid/invalid tests, permissions, integration/manual test records, and resolved defect list. |
| Technical documentation | 10% | Provide approved scope, use cases, architecture/ERD/data dictionary, API reference, installation/user guide, and diagrams. |
| Deployment and demonstration | 5% | Show running deployed service, HTTPS phone-to-server connection, installed APK, and the mandatory complete transaction. |

Do not claim a criterion is complete solely because a file or endpoint exists; capture the working evidence requested in the rubric.

## 17. Final pre-submission verification

Backend, against PostgreSQL:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
python manage.py spectacular --file openapi.yaml --validate
```

Flutter, against the intended deployment:

```powershell
flutter analyze
flutter test
flutter build apk --release --dart-define=API_BASE_URL=https://your-host
```

Then install the APK and complete the end-to-end demonstration. Attach actual command output and test records; do not substitute a successful local SQLite test for PostgreSQL deployment evidence.
