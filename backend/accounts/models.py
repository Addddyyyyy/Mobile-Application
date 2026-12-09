from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        RECORDS = "records", "Records Personnel"
        ADMIN = "admin", "Administrator"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    student_id = models.CharField(max_length=30, unique=True, null=True, blank=True)
    course = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)

    @property
    def is_staff_role(self):
        return self.role in (self.Role.RECORDS, self.Role.ADMIN)

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        if self.is_superuser and self.role == self.Role.STUDENT:
            self.role = self.Role.ADMIN
        self.is_staff = self.role in (self.Role.RECORDS, self.Role.ADMIN)
        if not self.student_id:
            self.student_id = None
        super().save(*args, **kwargs)
