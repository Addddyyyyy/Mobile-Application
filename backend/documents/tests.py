import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User

from .models import DocumentRequest, DocumentType, Status

TMP_MEDIA = tempfile.mkdtemp()
PDF = b"%PDF-1.4 test content"


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class DocumentRequestApiTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.doc = DocumentType.objects.create(name="Transcript of Records", requirements="ID")
        self.student = User.objects.create_user("stud", "s@x.com", "pass12345", first_name="S", last_name="One",
                                                student_id="2021-1")
        self.other = User.objects.create_user("stud2", "s2@x.com", "pass12345", first_name="S", last_name="Two",
                                              student_id="2021-2")
        self.staff = User.objects.create_user("rec", "r@x.com", "pass12345", role=User.Role.RECORDS,
                                              first_name="R", last_name="Staff")
        self.staff2 = User.objects.create_user("rec2", "r2@x.com", "pass12345", role=User.Role.RECORDS)

    def auth(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def make_request(self, user=None, files=True):
        self.auth(user or self.student)
        data = {"document_type": self.doc.id, "copies": 2, "purpose": "Employment"}
        if files:
            data["attachments"] = [SimpleUploadedFile("id.pdf", PDF, content_type="application/pdf")]
        return self.client.post("/api/requests/", data, format="multipart")

    # ---- authentication ----
    def test_register_and_login(self):
        self.client.credentials()
        r = self.client.post("/api/auth/register/", {
            "username": "newbie", "password": "Str0ng!pass", "first_name": "N", "last_name": "B",
            "email": "n@x.com", "student_id": "2022-9"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["user"]["role"], "student")
        r = self.client.post("/api/auth/login/", {"username": "newbie", "password": "Str0ng!pass"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("token", r.data)

    def test_login_invalid_credentials(self):
        r = self.client.post("/api/auth/login/", {"username": "stud", "password": "wrong"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.data["error"]["status"], 400)

    def test_register_cannot_choose_role(self):
        r = self.client.post("/api/auth/register/", {
            "username": "sneaky", "password": "Str0ng!pass", "first_name": "N", "last_name": "B",
            "email": "n@x.com", "student_id": "2022-8", "role": "admin"})
        self.assertEqual(r.json()["user"]["role"], "student")

    def test_requires_authentication(self):
        self.client.credentials()
        self.assertEqual(self.client.get("/api/requests/").status_code, 401)

    def test_document_catalog_is_public(self):
        self.client.credentials()

        response = self.client.get("/api/document-types/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["name"], self.doc.name)

    def test_expired_token_rejected(self):
        token = Token.objects.create(user=self.student)
        Token.objects.filter(pk=token.pk).update(created=timezone.now() - timedelta(days=30))
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(self.client.get("/api/requests/").status_code, 401)

    # ---- request creation ----
    def test_student_creates_request_with_number_and_history(self):
        r = self.make_request()
        self.assertEqual(r.status_code, 201, r.content)
        self.assertRegex(r.data["request_number"], r"^DR-\d{4}-\d{6}$")
        self.assertEqual(r.data["status"], "submitted")
        self.assertEqual(len(r.data["attachments"]), 1)
        self.assertEqual(len(r.data["history"]), 1)

    def test_request_numbers_are_unique(self):
        a = self.make_request().data["request_number"]
        b = self.make_request().data["request_number"]
        self.assertNotEqual(a, b)

    def test_invalid_copies_rejected(self):
        self.auth(self.student)
        r = self.client.post("/api/requests/", {"document_type": self.doc.id, "copies": 0, "purpose": "x"})
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/requests/", {"document_type": self.doc.id, "copies": 99, "purpose": "x"})
        self.assertEqual(r.status_code, 400)

    def test_bad_attachment_extension_rejected(self):
        self.auth(self.student)
        bad = SimpleUploadedFile("virus.exe", b"MZ....", content_type="application/octet-stream")
        r = self.client.post("/api/requests/", {"document_type": self.doc.id, "copies": 1, "purpose": "x",
                                                "attachments": [bad]}, format="multipart")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(DocumentRequest.objects.count(), 0)

    def test_attachment_content_mismatch_rejected(self):
        self.auth(self.student)
        fake = SimpleUploadedFile("fake.pdf", b"not really a pdf", content_type="application/pdf")
        r = self.client.post("/api/requests/", {"document_type": self.doc.id, "copies": 1, "purpose": "x",
                                                "attachments": [fake]}, format="multipart")
        self.assertEqual(r.status_code, 400)

    def test_staff_cannot_submit_requests(self):
        r = self.make_request(user=self.staff)
        self.assertEqual(r.status_code, 403)

    # ---- permissions ----
    def test_student_sees_only_own_requests(self):
        mine = self.make_request().data["id"]
        theirs = self.make_request(user=self.other).data["id"]
        self.auth(self.student)
        listing = self.client.get("/api/requests/").data["results"]
        self.assertEqual([x["id"] for x in listing], [mine])
        self.assertEqual(self.client.get(f"/api/requests/{theirs}/").status_code, 404)

    def test_student_cannot_change_status(self):
        rid = self.make_request().data["id"]
        r = self.client.post(f"/api/requests/{rid}/transition/", {"status": "under_verification"})
        self.assertEqual(r.status_code, 403)

    def test_other_student_cannot_download_attachment(self):
        data = self.make_request().data
        url = data["attachments"][0]["download_url"]
        self.auth(self.other)
        self.assertIn(self.client.get(url).status_code, (403, 404))
        self.auth(self.student)
        self.assertEqual(self.client.get(url).status_code, 200)

    # ---- workflow ----
    def test_full_workflow_to_release(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        for target in ("under_verification", "for_processing", "ready_for_release"):
            r = self.client.post(f"/api/requests/{rid}/transition/", {"status": target})
            self.assertEqual(r.status_code, 200, r.content)
            self.assertEqual(r.data["status"], target)
        r = self.client.post(f"/api/requests/{rid}/release/", {
            "recipient_name": "S One", "delivery_method": "pickup"})
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.data["status"], "released")
        self.assertEqual(r.data["release"]["recipient_name"], "S One")
        self.assertEqual(len(r.data["history"]), 5)
        self.auth(self.student)
        notes = self.client.get("/api/notifications/").data["results"]
        self.assertTrue(any("released" in n["message"] for n in notes))

    def test_invalid_transition_rejected(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        r = self.client.post(f"/api/requests/{rid}/transition/", {"status": "ready_for_release"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(DocumentRequest.objects.get(pk=rid).status, Status.SUBMITTED)

    def test_rejection_requires_reason(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        self.assertEqual(self.client.post(f"/api/requests/{rid}/transition/", {"status": "rejected"}).status_code, 400)
        r = self.client.post(f"/api/requests/{rid}/transition/", {"status": "rejected", "note": "Missing ID"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["rejection_reason"], "Missing ID")
        again = self.client.post(f"/api/requests/{rid}/transition/", {"status": "under_verification"})
        self.assertEqual(again.status_code, 400)  # rejected is final

    def test_cannot_release_via_transition_endpoint(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        r = self.client.post(f"/api/requests/{rid}/transition/", {"status": "released"})
        self.assertEqual(r.status_code, 400)

    def test_other_staff_cannot_act_on_assigned_request(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        self.client.post(f"/api/requests/{rid}/transition/", {"status": "under_verification"})
        self.auth(self.staff2)
        r = self.client.post(f"/api/requests/{rid}/transition/", {"status": "for_processing"})
        self.assertEqual(r.status_code, 403)

    def test_records_staff_can_only_assign_to_self(self):
        rid = self.make_request().data["id"]
        self.auth(self.staff)
        r = self.client.post(f"/api/requests/{rid}/assign/", {"assignee": self.staff2.id})
        self.assertEqual(r.status_code, 403)
        r = self.client.post(f"/api/requests/{rid}/assign/", {"assignee": self.staff.id})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["assigned_to_name"], self.staff.display_name)

    def test_add_attachment_only_while_verifying(self):
        rid = self.make_request(files=False).data["id"]
        self.auth(self.student)
        f = SimpleUploadedFile("extra.pdf", PDF, content_type="application/pdf")
        self.assertEqual(self.client.post(f"/api/requests/{rid}/attachments/", {"attachments": [f]},
                                          format="multipart").status_code, 201)
        DocumentRequest.objects.filter(pk=rid).update(status=Status.FOR_PROCESSING)
        f = SimpleUploadedFile("late.pdf", PDF, content_type="application/pdf")
        self.assertEqual(self.client.post(f"/api/requests/{rid}/attachments/", {"attachments": [f]},
                                          format="multipart").status_code, 400)

    # ---- reports / lists ----
    def test_reports_staff_only(self):
        self.make_request()
        self.assertEqual(self.client.get("/api/reports/summary/").status_code, 403)
        self.auth(self.staff)
        r = self.client.get("/api/reports/summary/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["total"], 1)
        self.assertEqual(r.data["by_status"]["submitted"], 1)

    def test_filter_search_and_pagination(self):
        for _ in range(12):
            self.make_request()
        self.auth(self.staff)
        page = self.client.get("/api/requests/").data
        self.assertEqual(page["count"], 12)
        self.assertEqual(len(page["results"]), 10)
        self.assertEqual(self.client.get("/api/requests/?status=released").data["count"], 0)
        self.assertEqual(self.client.get("/api/requests/?search=2021-1").data["count"], 12)

    def test_swagger_schema_generates(self):
        self.auth(self.staff)
        self.assertEqual(self.client.get("/api/schema/").status_code, 200)

    def test_admin_cannot_edit_workflow_state_directly(self):
        request_id = self.make_request().data["id"]
        admin = User.objects.create_superuser("siteadmin", "admin@example.com", "pass12345")
        self.client.force_login(admin)

        response = self.client.get(f"/django-admin/documents/documentrequest/{request_id}/change/")

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'name="status"')
        self.assertNotContains(response, 'name="assigned_to"')
        self.assertNotContains(response, 'name="rejection_reason"')
