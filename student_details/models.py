from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from django.core.validators import RegexValidator

# Validator for numbers only
NUMERIC_ONLY = RegexValidator(r'^\d+$', 'Only numbers are allowed.')

# Validator for alphabets only
ALPHABET_ONLY = RegexValidator(r'^[a-zA-Z\s]+$', 'Only alphabets are allowed.')

# Validator for date of birth (15 to 17 years old range)
def validate_dob(value):
    today = timezone.now().date()
    min_dob = today - timedelta(days=17 * 365)  # Max Age 17
    max_dob = today - timedelta(days=15 * 365)  # Min Age 15

    if value > max_dob or value < min_dob:
        raise ValidationError("Student must be between 15 to 17 years old.")

def validate_mobile(value):
    # Check if it's exactly 10 digits
    if not value.isdigit() or len(value) != 10:
        raise ValidationError("Mobile number must be exactly 10 digits.")

    # Block known invalid or fake numbers
    invalid_numbers = {
        '0000000000', '1234567890', '1111111111', '2222222222',
        '3333333333', '4444444444', '5555555555', '6666666666',
        '7777777777', '8888888888', '9999999999'
    }

    if value in invalid_numbers:
        raise ValidationError("Please enter a valid mobile number.")

    # Must start with 6, 7, 8, or 9
    if value[0] not in {'6', '7', '8', '9'}:
        raise ValidationError("Mobile number must start with 6, 7, 8, or 9.")

class StudentRecord(models.Model):
    REGISTER_NUMBER = models.CharField(max_length=4, unique=True, validators=[NUMERIC_ONLY])
    STUDENT_NAME = models.CharField(max_length=25, validators=[ALPHABET_ONLY])
    ADMISSION_NUMBER = models.CharField(max_length=6, unique=True, validators=[NUMERIC_ONLY])
    ADMISSION_DATE = models.DateField()
    FATHER_NAME = models.CharField(max_length=25, validators=[ALPHABET_ONLY])
    FATHER_MOBILE = models.CharField(max_length=10, validators=[NUMERIC_ONLY,validate_mobile])
    MOTHER_NAME = models.CharField(max_length=25, validators=[ALPHABET_ONLY])
    MOTHER_MOBILE = models.CharField(max_length=10, validators=[NUMERIC_ONLY,validate_mobile])
    DATE_OF_BIRTH = models.DateField(validators=[validate_dob])
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]
    GENDER = models.CharField(max_length=6, choices=GENDER_CHOICES)
    NATIONALITY = models.CharField(max_length=20, validators=[ALPHABET_ONLY])
    RELIGION = models.CharField(max_length=20, validators=[ALPHABET_ONLY])
    DISTRICT = models.CharField(max_length=20, validators=[ALPHABET_ONLY])
    MEDIUM_CHOICES = [('English', 'English')]
    MEDIUM_OF_INSTRUCTION = models.CharField(max_length=10, choices=MEDIUM_CHOICES, default='English')
    FEES_CHOICES = [('Yes', 'Yes'), ('No', 'No')]
    FEES_PAID = models.CharField(max_length=3, choices=FEES_CHOICES, default='No')
    SCHOLARSHIP_CHOICES = [('NSP', 'NSP'), ('SSP', 'SSP'), ('None', 'None')]
    SCHOLARSHIP = models.CharField(max_length=4, choices=SCHOLARSHIP_CHOICES)

    # Document Uploads
    STUDENT_PHOTO = models.ImageField(upload_to='documents/photo/')
    AADHAAR_CARD = models.ImageField(upload_to='documents/aadhaar/')
    CASTE_CERTIFICATE = models.ImageField(upload_to='documents/caste/',blank=True,null=True)
    BIRTH_CERTIFICATE = models.ImageField(upload_to='documents/birth/')
    PARENT_AADHAAR = models.ImageField(upload_to='documents/parent_aadhaar/')

    def str(self):
        return f"{self.REGISTER_NUMBER} - {self.STUDENT_NAME}"