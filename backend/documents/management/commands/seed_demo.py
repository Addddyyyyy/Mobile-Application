from django.core.management.base import BaseCommand

from accounts.models import User
from documents.models import DocumentType


class Command(BaseCommand):
    help = "Create demo catalog and accounts (development only)."

    def handle(self, *args, **opts):
        types = [
            ("Certificate of Enrollment", "Proof of current enrollment.",
             "Valid school ID\nSigned request form", "Processing takes 1-2 working days.",
             "Claim at the Records Office window 3 with a valid ID.", 50, 2),
            ("Certificate of Grades", "Official grades for a given term.",
             "Valid school ID\nClearance for the term", "One certificate per term requested.",
             "Claim at the Records Office window 2 with a valid ID.", 75, 3),
            ("Transcript of Records", "Official transcript of academic records.",
             "Valid school ID\nClearance\nOfficial receipt", "Allow 5-7 working days.",
             "Claim at the Records Office window 1; authorization letter if claimed by a representative.", 150, 7),
        ]
        for name, desc, req, guide, rel, fee, days in types:
            DocumentType.objects.update_or_create(name=name, defaults=dict(
                description=desc, requirements=req, guidelines=guide, release_instructions=rel,
                fee=fee, processing_days=days))
        users = [
            ("admin", "admin12345", User.Role.ADMIN, "Ada", "Admin", None),
            ("records1", "records12345", User.Role.RECORDS, "Rita", "Records", None),
            ("student1", "student12345", User.Role.STUDENT, "Sam", "Student", "2021-00001"),
        ]
        for username, pw, role, first, last, sid in users:
            if not User.objects.filter(username=username).exists():
                u = User.objects.create_user(username, f"{username}@example.com", pw, role=role,
                                             first_name=first, last_name=last, student_id=sid)
                if role == User.Role.ADMIN:
                    u.is_superuser = True
                    u.save()
        self.stdout.write(self.style.SUCCESS("Seeded. Logins: admin/admin12345, records1/records12345, student1/student12345"))
