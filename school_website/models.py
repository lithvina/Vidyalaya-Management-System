from django.db import models

class StudentApplication(models.Model):
    STANDARD_CHOICES = [
        ('LKG', 'LKG'), ('UKG', 'UKG'),
        ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
        ('6', '6'), ('7', '7'), ('8', '8'), ('9', '9'), ('10', '10'),
        ('Other', 'Other')
    ]

    CATEGORY_CHOICES = [
        ('General', 'General'), ('SC/ST', 'SC/ST'),
        ('OBC', 'OBC'), ('Other', 'Other')
    ]

    RELIGION_CHOICES = [
        ('Hindu', 'Hindu'), ('Christian', 'Christian'),
        ('Muslim', 'Muslim'), ('Other', 'Other')
    ]

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]

    standard = models.CharField(max_length=10, choices=STANDARD_CHOICES)
    applied_category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    student_name = models.CharField(max_length=100)
    dob = models.DateField()
    place_of_birth = models.CharField(max_length=100)
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=10)
    mother_tongue = models.CharField(max_length=50)
    nationality = models.CharField(max_length=50)
    religion = models.CharField(max_length=10, choices=RELIGION_CHOICES)
    previous_school = models.TextField(blank=True, null=True)
    grade = models.CharField(max_length=100)
    marks = models.CharField(max_length=50)
    max_marks = models.PositiveIntegerField()
    student_photo = models.ImageField(upload_to='student_photos/', blank=True, null=True)

    father_name = models.CharField(max_length=100)
    father_email = models.EmailField()
    father_mobile = models.CharField(max_length=10)
    father_office = models.TextField()

    mother_name = models.CharField(max_length=100)
    mother_email = models.EmailField()
    mother_mobile = models.CharField(max_length=10)
    mother_office = models.TextField()

    residential_address = models.TextField()
    declaration = models.BooleanField(default=False)

    def str(self):
        return self.student_name

    class Meta:
        db_table = 'application_studentapplication'