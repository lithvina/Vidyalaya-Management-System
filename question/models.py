from django.db import models
import os
import re
from django.core.exceptions import ValidationError


def validate_pdf_size(value):
    if not value:
        return  # skip if no file uploaded
    max_size = 4 * 1024 * 1024  # 4 MB
    if value.size > max_size:
        raise ValidationError("Error")
    if not value.name.lower().endswith('.pdf'):
        raise ValidationError("Error")


class QuestionPaper(models.Model):
        title = models.CharField(max_length=20)
        subject = models.CharField(max_length=100)
        year = models.IntegerField()
        pdf = models.FileField(
            upload_to='question_papers/',
            validators=[validate_pdf_size],
            blank=True,    # <-- Allows the form to leave it empty
            null=True      # <-- Allows the database to store NULL if no file
)

        def clean(self):
                super().clean()

                if self.title:
                    title = self.title.strip()

                    if not title:
                        raise ValidationError({'title': "The title cannot be empty or just spaces."})

                    # ✅ Allows letters and regular spaces
                    if not re.match(r'^[A-Za-z ]+$', title):
                        raise ValidationError({'title': "Title must contain only letters and spaces."})
                else:
                    raise ValidationError({'title': "Title is required."})

        def save(self, *args, **kwargs):
            self.full_clean()  # Enforce model validation
            super().save(*args, **kwargs)

        def delete(self, *args, **kwargs):
            if self.pdf and os.path.isfile(self.pdf.path):
                os.remove(self.pdf.path)  # Deletes file from media folder
            super().delete(*args, **kwargs)  # Deletes from database

        def __str__(self):
            return f"{self.subject} - {self.year}"

