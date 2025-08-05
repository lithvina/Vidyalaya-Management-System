from django import forms
import datetime
import re
from .models import QuestionPaper

class QuestionPaperForm(forms.ModelForm):
    class Meta:
        model = QuestionPaper
        fields = ['title', 'subject', 'year', 'pdf']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        current_year = datetime.datetime.now().year
        year_choices = [(str(y), str(y)) for y in range(2020, current_year + 1)]
        self.fields['year'].widget = forms.Select(choices=year_choices)
        self.fields['pdf'].required = False  # Optional for editing

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()

        if not title:
            raise forms.ValidationError("Title cannot be empty or just spaces.")

        if not re.match(r'^[A-Za-z ]+$', title):
            raise forms.ValidationError("Title must contain only letters and spaces.")

        return title
