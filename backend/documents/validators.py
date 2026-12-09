import os
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAGIC = {
    ".pdf": [b"%PDF"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
}


def validate_upload(f):
    """Extension whitelist, size limit and magic-byte check (not just the filename)."""
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"'{f.name}': only PDF, JPG and PNG files are allowed.")
    if f.size > settings.MAX_UPLOAD_BYTES:
        raise ValidationError(f"'{f.name}': file is larger than {settings.MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")
    if f.size == 0:
        raise ValidationError(f"'{f.name}': file is empty.")
    head = f.read(8)
    f.seek(0)
    if not any(head.startswith(sig) for sig in MAGIC[ext]):
        raise ValidationError(f"'{f.name}': file content does not match its extension.")


def attachment_upload_path(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"attachments/{instance.request_id}/{uuid.uuid4().hex}{ext}"
