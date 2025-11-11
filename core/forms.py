from django import forms
from .models import PeriodEntry

class PeriodEntryForm(forms.ModelForm):
    class Meta:
        model = PeriodEntry
        fields = ['start_date', 'end_date', 'notes']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Add any notes...'}),
        }
