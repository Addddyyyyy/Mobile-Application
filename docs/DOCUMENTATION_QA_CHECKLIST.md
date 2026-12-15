# Documentation and Quality Assurance Checklist

## 1. Approved scope

The Student Document Request, Processing, and Release Management System supports the electronic submission and tracking of requests for academic documents. Students use the Flutter Android app and authenticated API; records personnel use the web portal/API to review, assign, process, and record releases. Administrators manage users and the document catalog.

### Included

- Student, records personnel, and administrator accounts with role-based access.
- A read-only student-facing catalog of active document types, requirements, fees, processing estimates, guidelines, and release instructions.
- Request submission with document type, 1–10 copies, purpose, and optional validated attachments.
- Unique request numbers, request status, timestamps, status/assignment history, and in-app notifications.
- Staff assignment, request verification, processing, rejection with a reason, and release recording.
- Student request tracking, staff dashboard/reports, and CSV export through the web portal.
- Django REST Framework API, OpenAPI/Swagger documentation, and Flutter Android client.

### Explicitly excluded

- Creating, editing, correcting, or certifying official academic records.
- Replacing the Registrar or Student Information System as the authoritative source of academic records.
- Payment processing or fee collection. Catalog fees are informational.
- Push notifications; notifications are in-app only.
- Offline-first operation.

PostgreSQL is the target database for deployment and acceptance. SQLite may be used for local development checks, but does not demonstrate PostgreSQL acceptance.

## 2. Problem statement and measurable objectives

### Problem statement

Students need a reliable way to request academic documents and check request progress without repeatedly contacting the Records Office. Records personnel need a controlled queue to validate requirements, assign work, process requests, record releases, and review workload. Without a shared workflow, request status and handling history can be difficult to track consistently.

### Objectives and acceptance measures

| Objective | Measurable acceptance measure |
|---|---|
| Enable electronic request submission and tracking. | A student can submit an active document type with 1–10 copies and a purpose; the response and student request list show a unique request number, current status, and timestamps. |
| Preserve a traceable workflow. | Submission creates a history entry; every status transition and assignment creates a history entry with actor and timestamp; release creates one release record. |
| Enforce the approved status flow. | The system accepts only `submitted → under_verification → for_processing → ready_for_release → released`, with rejection allowed from `submitted` or `under_verification`; invalid transitions are rejected without changing the status. |
| Protect student and staff operations. | Students can access only their own requests and attachments and cannot invoke staff workflow actions; unauthenticated protected requests are rejected; staff actions honor assignment permissions. |
| Support staff operations and reporting. | Authorized staff can find and process requests, record release details, and access summary metrics; students are denied staff reports. |
| Provide a working mobile-to-backend demonstration. | A request submitted from Flutter persists in the backend, can be processed in the staff portal, and displays its final status and release information after the student refreshes the app. |

## 3. API endpoint documentation

**Base URL:** `http://<server>:8000` during local development; use HTTPS in deployment.

**Authentication:** Send `Authorization: Token <token>` for protected endpoints. Registration and login are public. The active document catalog is public.

**Content types:** JSON for ordinary API operations; `multipart/form-data` for request submission and attachment uploads. Request list endpoints are paginated except where noted.

| Method | Endpoint | Access | Purpose and input |
|---|---|---|---|
| `POST` | `/api/auth/register/` | Public | Register a student. Required fields include `username`, `password`, `first_name`, `last_name`, `email`, and `student_id`; public registration always creates a student role. Returns `201` with token and user profile. |
| `POST` | `/api/auth/login/` | Public | Authenticate with `username` and `password`. Returns `200` with token and user profile. |
| `POST` | `/api/auth/logout/` | Authenticated | Revoke the current token. Returns `204`. |
| `GET`, `PATCH` | `/api/auth/me/` | Authenticated | Read or update the caller's permitted profile fields. Role, username, and student ID are read-only. |
| `GET` | `/api/auth/staff/` | Staff | List active records/admin accounts available for assignment. |
| `GET` | `/api/document-types/` | Public | List active document catalog entries. |
| `GET` | `/api/document-types/{id}/` | Public | Retrieve one active catalog entry. |
| `GET` | `/api/requests/` | Authenticated | List the caller's requests (student) or staff-visible requests. Supports `status`, `document_type`, search, ordering, and `assigned=me`. |
| `POST` | `/api/requests/` | Student | Create a request using multipart fields `document_type` (active type ID), `copies` (1–10), `purpose`, and zero or more repeated `attachments` file fields. Returns `201` with request details. |
| `GET` | `/api/requests/{id}/` | Owner or staff | Retrieve request details, attachments/download links, history, release data, and allowed transitions. |
| `POST` | `/api/requests/{id}/attachments/` | Owner student | Upload one or more validated files while the request is submitted or under verification. |
| `POST` | `/api/requests/{id}/transition/` | Staff | Move to an allowed non-release status. JSON body: `{"status":"under_verification","note":"Optional note"}`. A rejection requires a non-empty `note`. |
| `POST` | `/api/requests/{id}/assign/` | Staff | Assign a request. JSON body: `{"assignee": <user-id>}`. Records personnel can assign to themselves; administrators may assign to eligible staff. |
| `POST` | `/api/requests/{id}/release/` | Staff | Record release. JSON body includes `recipient_name` and `delivery_method` (`pickup`, `courier`, or `email`), plus optional `note`. |
| `GET` | `/api/requests/{id}/history/` | Owner or staff | Retrieve the request's audit history. |
| `GET` | `/api/attachments/{id}/download/` | Owner or staff | Download a private attachment after access checks. |
| `GET` | `/api/notifications/` | Authenticated | List the caller's notifications; supports the `is_read` filter. |
| `POST` | `/api/notifications/{id}/read/` | Notification owner | Mark one owned notification as read. |
| `POST` | `/api/notifications/read-all/` | Authenticated | Mark all caller notifications as read. |
| `GET` | `/api/reports/summary/` | Staff | Retrieve request totals, status counts, turnaround summary, document-type totals, and monthly counts. |
| `GET` | `/api/schema/` | Browser/API | Retrieve the generated OpenAPI schema. |
| `GET` | `/api/docs/` | Browser | Open the Swagger UI. |

Common expected responses include `400` for invalid input or workflow transitions, `401` for unauthenticated access, and `403` for forbidden staff/role actions. Students attempting to retrieve another student's request receive no access to that object. Errors use the API's configured error response format.

## 4. End-to-end demonstration with representative sample records

Use the development-only accounts created by `python manage.py seed_demo` and fictional data. Do not use real student information in screenshots or recordings.

### Sample records

| Record | Representative values |
|---|---|
| Student account | `student1`, Sam Student, student ID `2021-00001` |
| Records account | `records1`, Rita Records |
| Administrator account | `admin`, Ada Admin |
| Document type | Certificate of Grades; fee `75.00` (informational); estimated processing `3` working days |
| Request input | 2 copies; purpose: `Employment application`; one valid sample PDF attachment |
| Expected request | A generated identifier in the form `DR-YYYY-NNNNNN`; initial status `submitted` |
| Release input | Recipient: `Sam Student`; delivery method: `pickup`; note: `Collected at Records Office` |

The request number above is generated by the system and will depend on the database record ID and creation year; the example is a format, not a pre-seeded request.

### Demonstration sequence and checks

1. Start PostgreSQL, apply migrations, run `python manage.py seed_demo`, and start Django. Configure Flutter with the backend URL reachable from the Android emulator/device.
2. Sign in to Flutter as `student1`; browse active document types and submit the representative request with two copies and a valid PDF.
   - [ ] Request is created successfully and displays its generated request number and `submitted` status.
   - [ ] A submission history entry and in-app notification are present.
3. Sign in to the Records Office portal as `records1`; open the same request and process it in order:
   - Assign to `records1` if needed.
   - Transition to `under_verification`.
   - Transition to `for_processing`.
   - Transition to `ready_for_release`.
   - Record release with the sample recipient and delivery method.
   - [ ] Each action is reflected in request status/history; release information is persisted.
4. Return to Flutter as `student1` and refresh the request.
   - [ ] Flutter displays the same request number, `released` status, release information, and updated history/notification.
5. Submit a second representative request and reject it from `submitted` or `under_verification`.
   - [ ] Rejection without a reason is rejected; rejection with a reason stores that reason and the history event.
6. Verify access controls with the student and staff accounts.
   - [ ] A student cannot view another student's request or download that student's attachment.
   - [ ] A student cannot perform staff workflow actions or view reports.
   - [ ] An unauthenticated protected request is rejected.
   - [ ] Invalid transitions do not change the stored status.
7. Preserve evidence: environment/date, account roles (never passwords), generated request number, expected/actual results, test output, and screenshot/video filenames. Also show the Swagger UI and staff report/dashboard.

## 5. System architecture diagram

```mermaid
flowchart LR
    Student[Student]
    Staff[Records personnel]
    Admin[Administrator]
    Mobile[Flutter Android app]
    Portal[Django template web portal]
    API[DRF API and token authentication]
    WebAuth[Django session authentication]
    Services[Shared validation and workflow services]
    DB[(PostgreSQL)]
    Files[(Private attachment storage)]
    Docs[OpenAPI schema and Swagger UI]

    Student --> Mobile
    Mobile -->|HTTPS JSON or multipart| API
    Staff --> Portal
    Admin --> Portal
    Portal --> WebAuth
    Portal --> Services
    API --> Services
    Services --> DB
    Services --> Files
    Docs --> API
```

The Flutter app communicates with the API. Records personnel use the web portal; both the API and portal use shared request validation/workflow services. PostgreSQL stores application records, while uploaded files are stored privately and served through permission-checked download endpoints. Local development may select SQLite, but the submitted/deployed architecture uses PostgreSQL.

## 6. ERD and data dictionary

### Entity relationship diagram

```mermaid
erDiagram
    USER ||--o{ DOCUMENT_REQUEST : submits
    USER o|--o{ DOCUMENT_REQUEST : assigned_to
    DOCUMENT_TYPE ||--o{ DOCUMENT_REQUEST : requested_as
    DOCUMENT_REQUEST ||--o{ ATTACHMENT : has
    USER o|--o{ ATTACHMENT : uploads
    DOCUMENT_REQUEST ||--o{ STATUS_HISTORY : logs
    USER o|--o{ STATUS_HISTORY : acts
    DOCUMENT_REQUEST ||--o| RELEASE_RECORD : release
    USER o|--o{ RELEASE_RECORD : releases
    USER ||--o{ NOTIFICATION : receives
    DOCUMENT_REQUEST o|--o{ NOTIFICATION : concerns
```

`||` denotes exactly one; `o|` denotes zero or one; `o{` denotes zero or many.

### Data dictionary

| Entity / table | Fields and rules |
|---|---|
| `accounts_user` (`USER`) | Django user primary key `id` (BigAutoField); unique `username`; password hash (never return/store plaintext); `first_name`, `last_name`, `email`; `role` (`student`, `records`, `admin`, default `student`); nullable unique `student_id`; optional `course` and `phone`; Django account flags. |
| `documents_documenttype` (`DOCUMENT_TYPE`) | `id` primary key; unique `name` (max 120); `description`, `requirements`, `guidelines`, `release_instructions` text; `fee` decimal(8,2), default 0; `processing_days` positive small integer, default 3; `is_active` boolean, default true. Only active types are listed to students and accepted for new requests. |
| `documents_documentrequest` (`DOCUMENT_REQUEST`) | `id` primary key; unique generated `request_number` (`DR-YYYY-NNNNNN`); `student_id` FK to user (`PROTECT`); `document_type_id` FK (`PROTECT`); `copies` positive small integer, constrained to 1–10; `purpose` (max 255); indexed `status` (`submitted`, `under_verification`, `for_processing`, `ready_for_release`, `released`, `rejected`); nullable `assigned_to_id` FK to user (`SET_NULL`); `rejection_reason`; indexed `created_at`; auto-updated `updated_at`. |
| `documents_attachment` (`ATTACHMENT`) | `id` primary key; `request_id` FK (`CASCADE`); private `file` storage path; `original_name` (max 255); `content_type` (max 100); `size` positive integer; nullable `uploaded_by_id` FK to user (`SET_NULL`); `uploaded_at`. |
| `documents_statushistory` (`STATUS_HISTORY`) | `id` primary key; `request_id` FK (`CASCADE`); `from_status` (blank on initial submission); `to_status`; nullable `actor_id` FK to user (`SET_NULL`); `note`; `created_at`. Records status changes and assignment events; assignment entries may have the same from/to status. |
| `documents_releaserecord` (`RELEASE_RECORD`) | `id` primary key; unique one-to-one `request_id` FK (`CASCADE`); `released_at`; `recipient_name` (max 150); `delivery_method` (`pickup`, `courier`, `email`); nullable `released_by_id` FK to user (`SET_NULL`); optional `note`. Created when a request is released. |
| `documents_notification` (`NOTIFICATION`) | `id` primary key; `user_id` FK (`CASCADE`); nullable `request_id` FK (`CASCADE`); `message` (max 300); `is_read` boolean, default false; `created_at`. |

Primary keys are generated by Django. Foreign keys express the relationships in the ERD; the listed delete behavior reflects the model definitions. Status history is an application-level audit trail.
