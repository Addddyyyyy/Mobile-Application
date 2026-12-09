# Final Capstone Documentation and Submission Guide

**Project:** Student Document Request, Processing, and Release Management System  
**Technology:** Django, Django REST Framework, Flutter/Dart, PostgreSQL  
**Purpose:** This is a paper-writing and final-package guide. Replace bracketed placeholders with actual names, dates, screenshots, test results, URLs, and signatures.

> Do not claim successful deployment, PostgreSQL use, tests, screenshots, or an acceptance result until that evidence is produced. Use only the current implementation facts stated below.

---

## 1. Manuscript Contents

Use the following order unless the adviser or institution requires otherwise.

1. Title Page
2. Approval Sheet
3. Certificate of Originality or Institutional Form
4. Abstract
5. Acknowledgement
6. Table of Contents
7. List of Tables
8. List of Figures
9. Acronyms and Terms
10. Chapter I: Introduction
11. Chapter II: Review of Related Literature and Systems
12. Chapter III: Research Methodology
13. Chapter IV: Results and Discussion
14. Chapter V: Summary, Conclusions, and Recommendations
15. References
16. Appendices

---

## 2. Project Identity and Scope

### Project Title

**Student Document Request, Processing, and Release Management System**

### Recommended Full Title

**A Django and Flutter-Based Student Document Request, Processing, and Release Management System**

### General Description

The project digitizes the submission, verification, processing, tracking, and release recording of academic document requests. Students submit requests and supporting attachments through a Flutter Android application. Records personnel use the Django web interface or authorized mobile views to review completeness, assign work, update statuses, reject deficient requests, and record document release. The system tracks the complete status history and notifications.

The scope is request management only. The system does not create or modify official academic records.

### Users

- **Student:** Registers, views the document catalog, submits and tracks requests, adds permitted attachments, and views notifications.
- **Records personnel:** Verifies requests, assigns work, performs authorized status transitions, rejects deficient requests, releases documents, and views reports.
- **Administrator:** Performs records-office management and has full authorized access to users, catalog data, and workflows.

### Approved Scope

- Role-based authentication and permissions
- Document catalog with requirements and release instructions
- Document request submission with copies and purpose
- Unique request number and submission timestamp
- Attachment upload and server-side validation
- Workflow:
  - Submitted
  - Under Verification
  - For Processing
  - Ready for Release
  - Released
- Rejection pathway with a required rejection reason
- Staff assignment
- Status history and staff action records
- In-app notifications
- Release details: date, recipient, and delivery method
- Processing dashboard and reports
- Django web interface and Flutter Android interface
- DRF APIs and OpenAPI documentation

### Explicitly Out of Scope

- Generating official certificates or transcripts
- Editing official academic records
- Payment processing unless separately designed and approved
- Courier integration unless separately added
- Mass document delivery through external email providers
- Attendance, inventory, farm, maintenance, or internship functionality

---

## 3. Chapter I: Introduction

### 3.1 Background of the Study

Write 2–4 paragraphs describing the existing manual or fragmented records-office process. State the business problem, not the system as the solution.

Suggested content:

- Students commonly submit document requests personally or through mixed communication channels.
- Requirements and request status may be difficult to verify.
- Records personnel need a centralized queue and traceable staff actions.
- Requests may lose status history or have inconsistent processing times.
- A web/mobile platform can provide centralized submission, controlled processing, notifications, and reporting.

Do not include unsupported claims about institutional practices. Adapt the wording to the assigned institution and actual data collected.

### 3.2 Statement of the Problem

Use a clear paragraph beginning:

> The Records Office lacks an integrated system for [describe the confirmed problem].

Include the following confirmed technical or operational concerns:

- Requests, attachments, status changes, and release actions are not centrally traceable.
- Students have limited real-time visibility of request progress.
- Records personnel need role-based queues and permitted workflow transitions.
- Processing time and document request volume are difficult to summarize.
- Unauthorized users must not access requests or attachments that belong to another person.

### 3.3 General Objective

> To develop and deploy a Django, Django REST Framework, and Flutter-based Student Document Request, Processing, and Release Management System for secure request submission, controlled processing, release recording, and status reporting.

### 3.4 Specific Objectives

1. Develop student, records personnel, and administrator account roles with server-side authorization.
2. Provide a document catalog containing requirements, guidelines, fee, processing estimate, and release instructions.
3. Implement request submission, unique request-number generation, and attachment validation.
4. Implement controlled workflow transitions and a rejection pathway.
5. Implement staff assignment, status history, and notifications.
6. Record release transactions with recipient and delivery method.
7. Generate request, pending queue, document-type, and turnaround reports.
8. Develop an Android Flutter application that uses actual DRF endpoints.
9. Validate database, API, security, mobile, and end-to-end behavior.
10. Produce deployment, installation, user, and technical documentation.

### 3.5 Scope and Delimitations

State the intended users, devices, environment, and system boundaries.

Example:

> The system supports students and authorized records-office personnel through a Flutter Android application and Django web portal. It requires a network connection and uses PostgreSQL for persisted data in the acceptance environment. It manages requests and release transactions but does not generate or alter official academic records.

Mention tested limitations only after testing, such as local emulator/physical-device results or a specific hosting environment.

### 3.6 Significance of the Study

Prepare separate subsections for:

- Students
- Records Office personnel
- Administrators
- Future developers/researchers
- Institution

### 3.7 Definition of Terms

Include only terms that may need clarification:

- Django
- Django REST Framework
- Flutter
- PostgreSQL
- API
- REST
- Token authentication
- Role-based access control
- Object-level permission
- Request status
- Status history
- Turnaround time
- Attachment
- Release record
- APK

---

## 4. Chapter II: Review

### 4.1 Literature and Existing System Areas

Review sources related to:

- Records and document workflow automation
- Django web applications
- REST API integration
- Flutter mobile applications
- Role-based access control
- Audit trails and status history
- Database integrity and secure file handling
- Deployment and testing

Use credible academic, technical, and official documentation sources. Cite Django, DRF, Flutter, PostgreSQL, and Android security documentation where applicable.

### 4.2 Related Systems/Synthesis

Create a table containing:

| Existing System | Existing Function | Limitation | Your Project Contribution |
|---|---|---|---|

The synthesis should explain what the proposed system improves and avoid copying descriptions from unrelated systems.

---

## 5. Chapter III: Methodology

### 5.1 Software Development Method

State the method actually used. If Agile/Scrum-like iterations were used, describe sprint or cycle phases:

1. Requirements and scope approval
2. Data and use-case modeling
3. Backend and database implementation
4. Web administration implementation
5. DRF API implementation
6. Flutter implementation
7. Integration and testing
8. Deployment and evaluation

Do not describe a method without evidence of how it was used.

### 5.2 Requirements Analysis

List functional and non-functional requirements.

**Functional examples**

- Student login and profile
- Document catalog retrieval
- Request creation and status tracking
- Attachment upload and download
- Verification and workflow transitions
- Staff assignment
- Rejection and release
- Notifications
- Reports

**Non-functional examples**

- Authentication and role/object authorization
- Input validation
- Auditability
- Responsive Android layout
- Meaningful loading and error states
- PostgreSQL referential integrity
- Private attachment storage
- Repeatable migrations

### 5.3 Use-Case Model

The use-case diagram is already available in [PROJECT5_SUBMISSION_GUIDE.md](PROJECT5_SUBMISSION_GUIDE.md). Include the actors and use cases in the manuscript:

- Student: register/sign in, browse catalog, submit request, view own requests, add attachments, view history and notifications
- Records personnel: sign in, review, assign, process, reject, release, report
- Administrator: manage users/catalog and perform authorized processing functions

Provide one essential description for each principal use case:

| Use Case | Actor | Preconditions | Main Flow | Postconditions |
|---|---|---|---|---|

### 5.4 System Architecture

Use this architecture in the paper:

```text
Flutter Android Application
        |
        | HTTP/HTTPS, JSON, multipart file upload
        v
Django REST Framework API
        |
        | Django ORM and business services
        v
PostgreSQL Database
        ^
        |
Django Web Portal / Django Admin
```

Explain that Django templates serve the records-office interface and that Flutter consumes the same protected API data.

### 5.5 Database Design

Principal entities:

- `User`
- `DocumentType`
- `DocumentRequest`
- `Attachment`
- `StatusHistory`
- `ReleaseRecord`
- `Notification`

Include the ERD from [DESIGN_DOCS.md](DESIGN_DOCS.md) and describe:

- One student can submit many document requests.
- One document type can be requested many times.
- One request can have many attachments.
- One request has append-only status history records.
- One request can have one release record.
- One user can receive many notifications.
- Request foreign keys protect request integrity and staff assignment uses a nullable foreign key.

### 5.6 Implementation Technology

| Layer | Technology | Role |
|---|---|---|
| Backend | Python/Django | Web application, ORM, authentication, administration |
| API | Django REST Framework | JSON endpoints, serializers, permissions, validation |
| Database | PostgreSQL | Persistent relational data |
| Web administration | Django templates, HTML, CSS, JavaScript, Bootstrap | Records-office interface |
| Mobile | Flutter/Dart | Android student and staff interface |
| API documentation | OpenAPI/drf-spectacular and Swagger | Endpoint documentation |
| Source control | Git | Complete project history and distribution |

The repository also includes Django migrations and a development SQLite file. PostgreSQL remains the required final acceptance database; do not present SQLite as the final deployment database.

---

## 6. Chapter IV: Implementation and Results

### 6.1 Django and Database Implementation

Document:

- Custom `accounts.User` model with `student`, `records`, and `admin` roles
- Password hashing and Django authentication
- Django migrations and database constraints
- Document catalog and request models
- Unique generated request number
- 1–10 copy validation
- Status choices and status history
- Attachment private storage
- Release one-to-one record
- Notifications

Insert screenshots of:

- Django admin
- PostgreSQL database or migration success
- Dashboard
- Request queue
- Request detail
- Reports

### 6.2 API Implementation

Document the implementation with:

- Authentication endpoints
- Public catalog endpoints
- Request endpoints
- Transition, assignment, attachment, release, notification, and report endpoints
- Pagination, search, filtering, ordering
- Swagger UI

Use the endpoint table in [PROJECT5_SUBMISSION_GUIDE.md](PROJECT5_SUBMISSION_GUIDE.md#9-api-endpoint-reference).

State actual HTTP behavior:

- `201` for successful creation
- `200` for successful reads/actions
- `400` for invalid input
- `401` for unauthenticated access or expired tokens
- `403` for authenticated but unauthorized access
- `404` for isolated records that the caller may not retrieve

### 6.3 Workflow Implementation

Explain and insert a workflow diagram:

```text
Submitted
   |----------------------> Rejected
   v
Under Verification
   |----------------------> Rejected
   v
For Processing
   v
Ready for Release
   v
Released
```

State that rejected and released requests are terminal states. Staff cannot skip the permitted sequence. Staff assignment rules and row locking enforce processing control.

### 6.4 Flutter Implementation

Insert source structure and screenshots for:

- Login and registration
- Document catalog
- Request list
- New request form
- Attachment upload
- Request detail/history
- Notifications/profile
- Loading, empty, invalid, and server-error states
- Staff queue/actions if staff mobile screens are included in the submitted build

Explain that the app obtains and stores authentication tokens securely, sends protected requests to the API, and handles expired-session responses.

Do not claim a staff mobile workflow if the final APK does not demonstrate it.

### 6.5 Security and Data Integrity

Cover:

- Expiring DRF token authentication
- Server-side role permissions
- Object-level request isolation
- Private attachment endpoint
- Registration cannot assign an administrator or records role
- Staff assignment restrictions
- Validated transitions
- Release details requirement
- Rejection reason requirement
- Attachment extension/content validation
- Password hashing
- Protected report endpoints
- Database constraints and foreign keys

---

## 7. Testing

### 7.1 Testing Approach

Record:

- Unit/integration tests
- API tests
- Permission tests
- Database/migration checks
- Flutter analysis/build/tests
- Manual web/mobile tests
- End-to-end acceptance test

Suggested commands:

```powershell
cd backend
python manage.py test
python manage.py makemigrations --check --dry-run
python manage.py check
```

```powershell
cd mobile
flutter analyze
flutter test
flutter build apk --release --dart-define=API_BASE_URL=https://<deployed-host>
```

If Flutter tests or a release build have not been run, mark them as pending and do not present passing test evidence.

### 7.2 Core Test Cases

Use the following table in the manuscript or appendix. Replace `Result` with `Pass` or `Fail` and cite a screenshot, log, or test name.

| ID | Test | Expected Result | Result/Evidence |
|---|---|---|---|
| T01 | Register a student | `201`; role is student | |
| T02 | Login with wrong password | `400` error envelope | |
| T03 | Protected call without/with expired token | `401` | |
| T04 | Submit request with valid PDF | `201`; unique number; history row | |
| T05 | Submit with `.exe` or invalid PDF content | `400`; no request saved | |
| T06 | Student retrieves another student's request | `404` | |
| T07 | Student invokes staff transition | `403` | |
| T08 | Skip a workflow step | `400`; status unchanged | |
| T09 | Reject without reason | `400` | |
| T10 | Other staff acts on another staff member's assigned request | `403` | |
| T11 | Release without recipient/delivery details | `400` | |
| T12 | Complete request to Released | Released status; release record; notification; five status-history rows for a normal full flow | |
| T13 | Download another student's attachment | `403` or `404` | |
| T14 | Student retrieves staff report | `403` | |
| T15 | Flutter server unavailable | Friendly error; no crash | |
| T16 | Expired token in Flutter | Logout/notice; protected data unavailable | |
| T17 | Pagination and filtering | 10 results per page plus correct status/search filters | |
| T18 | OpenAPI schema generation | Swagger schema is available | |

### 7.3 Defect Record

For every defect found:

| Defect ID | Area | Description | Severity | Resolution | Verification |
|---|---|---|---|---|---|

Include only defects encountered and resolved. Do not include unresolved defects as passing.

### 7.4 Results and Discussion

Present results by rubric area:

- Functional completeness
- Backend/API implementation
- Flutter mobile application
- Database integrity
- Testing/software quality
- Technical documentation
- Deployment/demonstration

Discuss not only that features worked, but what evidence demonstrates each result.

---

## 8. Chapter V: Summary, Conclusions, and Recommendations

### 8.1 Summary

Summarize:

- Problem addressed
- Approved scope
- Architecture
- Main implemented functions
- Technology used
- Testing and deployment evidence

### 8.2 Conclusions

Conclude whether each objective was achieved. Avoid generic statements such as “the project was successful” unless supported by the test and acceptance results.

### 8.3 Recommendations

Recommend future work based on approved scope:

- Rate limiting and additional security hardening
- Production media storage and backup strategy
- Email/SMS notification provider integration
- Advanced reporting and export formats
- Automated real-institution integration
- Accessibility/usability study
- Containerized deployment and CI/CD
- Enhanced staff mobile management if required

Do not recommend features that would change the approved scope as if they are already included.

---

## 9. Diagrams and Figures to Include

Provide clear, readable exports rather than screenshots of source code.

### Required

- Use-case diagram
- System architecture diagram
- ERD
- Request workflow diagram
- Navigation/wireframe figures
- Django dashboard screenshot
- Django request detail screenshot
- Flutter login/catalog/request-detail screenshots
- Swagger endpoint documentation screenshot
- PostgreSQL migration/database evidence
- Mandatory end-to-end demonstration screenshots

### Wireframes

Flutter:

- Login
- Registration
- Catalog
- Request list
- New request
- Request detail
- Notifications
- Profile
- Staff queue/action view, if applicable

Web:

- Login
- Dashboard
- Request queue
- Request detail
- Reports

Number every figure and table consistently. Repeat the system title in the figure caption.

---

## 10. Data Dictionary and Test Evidence

Use [DESIGN_DOCS.md](DESIGN_DOCS.md) for the data dictionary. Include:

- Table/entity name
- Field name
- Data type
- Length
- Key
- Nullability
- Description
- Validation or constraint

Example entities to document:

- `accounts_user`
- `documents_documenttype`
- `documents_documentrequest`
- `documents_attachment`
- `documents_statushistory`
- `documents_releaserecord`
- `documents_notification`

Record test evidence separately:

- Command/output screenshot
- Test date
- Tester
- Environment
- Device/OS or emulator
- Backend URL
- Database engine
- Expected and actual result
- Evidence filename

---

## 11. Mandatory Acceptance Demonstration Script

Use fictional or non-sensitive sample data.

1. Start PostgreSQL and apply migrations.
2. Start Django on `0.0.0.0:8000` or the deployed HTTPS host.
3. Open Flutter on an Android emulator or physical device.
4. Sign in as a student.
5. Browse the active document catalog.
6. Create a valid request with a permitted PDF.
7. Confirm the API response and unique request number.
8. Confirm the request exists in PostgreSQL or Django administration.
9. Sign in to Django web as `records1`.
10. Open the matching request.
11. Assign it if necessary.
12. Move it through the allowed workflow:
    - Under Verification
    - For Processing
    - Ready for Release
13. Record release with recipient and delivery method.
14. Confirm status history and notification creation.
15. Return to Flutter as the student.
16. Refresh the request and show Released status, release information, and history.
17. Demonstrate one rejection using a second request and a rejection reason.
18. Demonstrate security isolation:
    - No token
    - Another student
    - Student attempting staff action
    - Student attempting staff report
19. Show the installed release APK, Swagger, reports, test output, and deployed HTTPS connection.

Use a demo account and request number in the manuscript. Do not include passwords or real user data.

---

## 12. Final Submission Package

Prepare a clearly labeled folder:

```text
Student_Document_Request_Capstone/
  01_Manuscript/
    Final_Manuscript.docx
    Abstract.pdf
  02_Source_Code/
    backend/
    mobile/
  03_APK/
    app-release.apk
  04_Database/
    migrations/
    non_sensitive_seed.sql or demo seed instructions
  05_Documentation/
    README.md
    GUIDE.md
    Project5_Submission_Guide.pdf
    Design_Documents.pdf
    API_Documentation.pdf or OpenAPI export
    UserManual.pdf
    DeploymentGuide.pdf
  06_Testing/
    Test_Cases.xlsx or .pdf
    Test_Output.pdf
    Defect_List.xlsx
  07_Diagrams/
  08_Demo_Evidence/
    screenshots/
    walkthrough-video.mp4
  09_Git/
    repository-link.txt
  Evaluation_Rubric.xlsx or .pdf
```

Do not place local SQLite, private media, secrets, `.env`, signing keys, build cache, or real personal records in the package unless explicitly approved and safely redacted.

### Submission Acceptance Checklist

- [ ] Manuscript problem, objectives, scope, design, implementation, testing, conclusion, and recommendations are complete.
- [ ] Title page, approval sheet, abstract, TOC, tables, figures, and appendices are present.
- [ ] Scope matches Project 5 and no unsupported official-record features are claimed.
- [ ] Django backend, requirements/dependency file, and safe environment example are included.
- [ ] PostgreSQL migrations and non-sensitive demo data are included.
- [ ] DRF endpoints are working and OpenAPI/Swagger evidence is included.
- [ ] Flutter source, Android platform files, and release APK are included.
- [ ] APK was tested against the deployed backend.
- [ ] Architecture, ERD, data dictionary, use cases, and wireframes are included.
- [ ] Functional, integration, invalid-input, security, and permission tests are recorded.
- [ ] Deployment URL or access instructions are included and validated.
- [ ] Git repository URL and setup instructions are included.
- [ ] No password, secret, signing key, real student data, or private attachment is committed.
- [ ] Mandatory Flutter → DRF → PostgreSQL → Django web → Flutter transaction is demonstrated.
- [ ] Each critical security and workflow check passes.
- [ ] Presentation and video are prepared from the same application build used for the final package.

---

## 13. Required Paper Tables

Prepare these exact or equivalent tables:

- Project/system scope
- Functional requirements
- Non-functional requirements
- Actor/use-case summary
- Essential use-case descriptions
- Entity and field data dictionary
- API endpoint reference
- Technology and component list
- Test plan
- Test results
- Defects and resolutions
- Rubric evidence
- Submission package index
- Evaluation score sheet blank

---

## 14. Rubric Evidence Map

| Criterion | Weight | Paper/Presentation Evidence |
|---|---:|---|
| Functional Completeness | 25% | Request catalog, submission, verification, processing, release, rejection, history, notifications, reports |
| Backend and API Implementation | 20% | Django apps, DRF endpoints, authentication, permissions, validation, Swagger, HTTP codes |
| Flutter Mobile Application | 20% | Installed APK, actual API data, student/staff navigation, loading/error/offline handling |
| Database Design and Integrity | 10% | ERD, constraints, relationships, migrations, status audit trail, release one-to-one |
| Testing and Software Quality | 10% | Test cases, test output, integration evidence, permission tests, resolved defects |
| Technical Documentation | 10% | Scope, SRS, use cases, architecture, ERD, data dictionary, API, installation, user manual |
| Deployment and Demonstration | 5% | Running backend, PostgreSQL, phone-to-server connection, live complete transaction |

---

## 15. User Manual Content

### Student Manual

- Register/login/logout
- Update permitted profile fields
- View document types and requirements
- Submit a request
- Attach supporting files
- Track status and history
- View release instructions
- View notifications

### Records Personnel Manual

- Staff login
- Dashboard and queue
- Open and verify a request
- Assign a request
- Perform permitted status updates
- Reject with a reason
- Release a document
- View processing reports
- Export CSV if demonstrated

### Administrator Manual

- Login
- Create/manage staff and catalog records
- Review role assignments
- Use Django admin
- Access reports and system records

Include screenshots and the exact navigation labels used in the final build.

---

## 16. Deployment and Installation Evidence

Document:

- Operating system
- Python version
- Django version
- PostgreSQL version
- Flutter and Android SDK versions
- Android target/API level
- Network/hosting method
- Domain/IP address
- HTTPS configuration
- Environment variables names, excluding values
- Migration command
- Demo seed command
- Server startup command
- Android emulator/physical-device instructions
- Release APK build command
- Backup and restore procedure
- Known limitations

Do not publish database passwords, `DJANGO_SECRET_KEY`, signing keys, service credentials, or private user data.

---

## 17. Git and Repository Evidence

Before submission:

```powershell
git status
git log --oneline
git remote -v
```

Include in the repository:

- Complete backend
- Migrations
- Templates/static files
- Flutter source
- Android project
- `pubspec.lock`
- `requirements.txt`
- Safe `.env.example`
- README and setup guide
- Design documents
- Test files

Exclude:

- `.env`
- `db.sqlite3`
- `private_media/`
- Signing keys
- Passwords
- Personal records
- Flutter/backend build output

---

## 18. Presentation Slide Guide

Recommended 12–15 slides:

1. Title and team
2. Problem and project scope
3. Objectives
4. System users
5. Use-case diagram
6. System architecture
7. ERD/data model
8. Django web implementation
9. DRF/API implementation
10. Flutter implementation
11. Workflow and release process
12. Security and testing
13. Deployment
14. Live mandatory transaction
15. Conclusion and recommendations

Keep implementation screenshots readable. End with the system URL, demo account role labels, and source/APK location.

---

## 19. Final Reviewer Questions

Be ready to answer:

- What problem does the system solve?
- Why is this the approved scope?
- How does role-based access work?
- How are workflow transitions controlled?
- How is an unauthorized request or attachment prevented?
- What happens if a rejection has no reason?
- How is staff assignment restricted?
- How are request numbers generated?
- How is turnaround time computed?
- How does Flutter authenticate and handle an expired token?
- How does PostgreSQL differ from SQLite in this project?
- What is the purpose of StatusHistory?
- How is release information stored?
- What tests prove permission and integration behavior?
- What happens during the mandatory demonstration if the network is unavailable?

Prepare screenshots or logs for each answer.
