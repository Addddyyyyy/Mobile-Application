# Project 5 design references

For the approved scope, installation instructions, complete system/use-case diagrams, detailed use-case descriptions, API endpoints, acceptance demonstration, submission checklist, and rubric mapping, see the [Project 5 submission guide](PROJECT5_SUBMISSION_GUIDE.md). This file retains the supplemental ERD, data dictionary, wireframe list, and test-record template.

## ERD (Mermaid: paste into https://mermaid.live or a Markdown viewer)
```mermaid
erDiagram
  USER ||--o{ DOCUMENT_REQUEST : "submits (student)"
  USER ||--o{ DOCUMENT_REQUEST : "assigned to (staff)"
  DOCUMENT_TYPE ||--o{ DOCUMENT_REQUEST : "requested as"
  DOCUMENT_REQUEST ||--o{ ATTACHMENT : has
  DOCUMENT_REQUEST ||--o{ STATUS_HISTORY : logs
  DOCUMENT_REQUEST ||--o| RELEASE_RECORD : "released via"
  USER ||--o{ NOTIFICATION : receives
  DOCUMENT_REQUEST ||--o{ NOTIFICATION : about
```

## Data dictionary
**accounts_user**: id PK; username unique; password hash; first_name, last_name, email; role {student, records, admin}; student_id unique nullable; course; phone; is_active.

**documents_documenttype**: id PK; name unique; description; requirements (one per line); guidelines; release_instructions; fee decimal(8,2); processing_days; is_active.

**documents_documentrequest**: id PK; request_number unique (`DR-YYYY-NNNNNN`); student_id FK->user (PROTECT); document_type_id FK (PROTECT); copies 1-10 (CHECK); purpose; status {submitted, under_verification, for_processing, ready_for_release, released, rejected} indexed; assigned_to_id FK->user nullable; rejection_reason; created_at indexed; updated_at.

**documents_attachment**: id PK; request_id FK (CASCADE); file (private storage path); original_name; content_type; size; uploaded_by_id; uploaded_at.

**documents_statushistory** (append-only): id PK; request_id FK; from_status; to_status; actor_id; note; created_at.

**documents_releaserecord**: id PK; request_id OneToOne; released_at; recipient_name; delivery_method {pickup, courier, email}; released_by_id; note.

**documents_notification**: id PK; user_id FK; request_id FK nullable; message; is_read; created_at.

## Use-case index

The actors and essential descriptions for student registration, catalog browsing, request submission/tracking, verification, assignment, processing, release, reports, and administration are in the [Project 5 submission guide](PROJECT5_SUBMISSION_GUIDE.md#7-use-case-model).

## Wireframes to draw
Flutter: Login, Register, Request list, New request, Request detail (student), Request detail (staff actions), Updates, Profile. Web: Login, Dashboard, Request list, Request detail, Reports.

## Test case table (fill in Result/Evidence)
| ID | Scenario | Expected | Result |
|---|---|---|---|
| T01 | Register student | 201, role=student | |
| T02 | Login wrong password | 400, error envelope | |
| T03 | Call API without token / expired token | 401 | |
| T04 | Submit request with PDF | 201, unique number, history row | |
| T05 | Submit with .exe or fake PDF | 400, nothing saved | |
| T06 | Student opens another student's request | 404 | |
| T07 | Student calls transition | 403 | |
| T08 | Skip a workflow step | 400, status unchanged | |
| T09 | Reject without reason | 400 | |
| T10 | Staff B acts on staff A's request | 403 | |
| T11 | Release without details | 400 | |
| T12 | Full flow to Released | status + notifications + history (5 rows) | |
| T13 | Download attachment as other student | 403 | |
| T14 | Reports as student | 403 | |
| T15 | Flutter: offline submit | friendly error, no crash | |
| T16 | Flutter: expired token | auto logout + notice | |
