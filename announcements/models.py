from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
import os
import imghdr

def validate_announcement_file(value):
    allowed_image_types = ["jpeg", "png", "gif"]  
    allowed_document_types = [".pdf"]  

    max_image_size = 4 * 1024 * 1024  # 4 MB
    max_document_size = 4 * 1024 * 1024  # 4 MB

    ext = os.path.splitext(value.name)[1].lower() 
    file_type = imghdr.what(value)  

    if file_type in allowed_image_types:
        if value.size > max_image_size:
            raise ValidationError("Image size must not exceed 4MB.")
    elif ext in allowed_document_types: 
        if value.size > max_document_size:
            raise ValidationError("PDF size must not exceed 4MB.")
    else:
        raise ValidationError("Only PDF, JPG, PNG, and GIF files are allowed.")

def validate_announcement_length(value):
    max_length = 50
    if len(value) > max_length:
        raise ValidationError(f"Announcement must be at most {max_length} characters long.")

class Announcement(models.Model):
    content = models.TextField(validators=[validate_announcement_length])
    expiry_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to="uploads/", blank=True, null=True, validators=[validate_announcement_file])

    def __str__(self):
        return f"{self.content[:30]} - Expires on {self.expiry_date}"

    def is_expired(self):
        return self.expiry_date < timezone.now().date()

    def delete(self, *args, **kwargs):
        if self.file and os.path.isfile(self.file.path):
            os.remove(self.file.path)
        super().delete(*args, **kwargs)
