from django.db import models

class StudentApplication(models.Model):
    id = models.AutoField(primary_key=True)
    standard = models.CharField(max_length=10)
    applied_category = models.CharField(max_length=20)
    student_name = models.CharField(max_length=25)
    dob = models.DateField()
    place_of_birth = models.CharField(max_length=20)
    gender = models.CharField(max_length=10)
    blood_group = models.CharField(max_length=3)
    mother_tongue = models.CharField(max_length=10)
    nationality = models.CharField(max_length=10)
    religion = models.CharField(max_length=10)
    previous_school = models.TextField()
    grade = models.CharField(max_length=2)
    max_marks = models.PositiveIntegerField()
    marks = models.CharField(max_length=3)
    student_photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)
    father_name = models.CharField(max_length=25)
    father_email = models.EmailField()
    father_mobile = models.CharField(max_length=10)
    father_office = models.TextField()
    mother_name = models.CharField(max_length=25)
    mother_email = models.EmailField()
    mother_mobile = models.CharField(max_length=10)
    mother_office = models.TextField()
    residential_address = models.TextField()
    declaration = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('selected', 'Selected'), ('rejected', 'Rejected')],
        default='pending'
    )

    def save(self, *args, **kwargs):
        if self.status:
            self.status = self.status.strip().lower()  # Store consistently in lowercase
        super().save(*args, **kwargs)


    class Meta:
        db_table = 'application_studentapplication'  # Ensure it matches your MySQL table name