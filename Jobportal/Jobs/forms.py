from django import forms
from .models import SeekerProfile

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = SeekerProfile
        fields = ['full_name', 'mobile_number', 'current_city', 'total_experience_years', 'current_salary_lpa']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'mobile_number': forms.TextInput(attrs={'class': 'form-control'}),
            'current_city': forms.TextInput(attrs={'class': 'form-control'}),
            'total_experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'current_salary_lpa': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = SeekerProfile
        fields = ['resume']
        widgets = {
            'resume': forms.FileInput(attrs={'class': 'form-control-file'}),
        }
