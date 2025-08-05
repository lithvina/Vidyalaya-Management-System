from django import forms
from .models import StudentRecord
from datetime import timedelta
from django.utils import timezone

class StudentRecordForm(forms.ModelForm):
    class Meta:
        model = StudentRecord
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Fields that should only accept alphabets
        alphabet_fields = ['STUDENT_NAME', 'FATHER_NAME', 'MOTHER_NAME', 'NATIONALITY', 'RELIGION', 'DISTRICT']
        for field in alphabet_fields:
            self.fields[field].widget.attrs.update({
                'pattern': '^[a-zA-Z\s]*$',
                'title': 'Only alphabets are allowed.'
            })

        # Fields that should only accept numbers
        number_fields = ['REGISTER_NUMBER', 'FATHER_MOBILE', 'MOTHER_MOBILE']
        for field in number_fields:
            self.fields[field].widget.attrs.update({
                'pattern': '^[0-9]*$',
                'title': 'Only numbers are allowed.'
            })

        # Date Fields
        self.fields['ADMISSION_DATE'].widget = forms.DateInput(attrs={'type': 'date'})
        self.fields['DATE_OF_BIRTH'].widget = forms.DateInput(attrs={
            'type': 'date',
            'min': (timezone.now().date() - timedelta(days=17 * 365)).isoformat(),
            'max': (timezone.now().date() - timedelta(days=15 * 365)).isoformat()
        })