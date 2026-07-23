from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    institution = forms.CharField(max_length=255, required=False)
    department = forms.CharField(max_length=255, required=False)
    designation = forms.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.institution = self.cleaned_data.get('institution', '')
            profile.department = self.cleaned_data.get('department', '')
            profile.designation = self.cleaned_data.get('designation', '')
            profile.save()
        return user



class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['institution', 'department', 'designation', 'phone']
