from django.contrib import admin
from .models import StudentRecord

@admin.register(StudentRecord)
class StudentRecordAdmin(admin.ModelAdmin):
    list_display = (
        'REGISTER_NUMBER', 'STUDENT_NAME', 'ADMISSION_NUMBER', 
        'ADMISSION_DATE', 'FATHER_NAME', 'FATHER_MOBILE', 
        'MOTHER_NAME', 'MOTHER_MOBILE', 'DATE_OF_BIRTH', 
        'GENDER', 'NATIONALITY', 'RELIGION', 'DISTRICT', 
        'MEDIUM_OF_INSTRUCTION', 'FEES_PAID', 'SCHOLARSHIP'
    )
    list_filter = ('DISTRICT', 'RELIGION', 'FEES_PAID', 'SCHOLARSHIP')
    search_fields = ('REGISTER_NUMBER', 'STUDENT_NAME', 'FATHER_MOBILE')