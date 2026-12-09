from django.test import TestCase

from .models import User


class UserRoleTests(TestCase):
    def test_staff_flag_tracks_role_changes(self):
        user = User.objects.create_user("records", password="pass12345", role=User.Role.RECORDS)
        self.assertTrue(user.is_staff)

        user.role = User.Role.STUDENT
        user.save()

        user.refresh_from_db()
        self.assertFalse(user.is_staff)

    def test_superuser_is_promoted_to_admin_role(self):
        user = User.objects.create_superuser("root", "root@example.com", "pass12345")
        self.assertEqual(user.role, User.Role.ADMIN)
        self.assertTrue(user.is_staff)
