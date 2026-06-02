# movies/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class StudentSignUpForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=150,
        required=False,
        label="Full Name"
    )
    email = forms.EmailField(
        required=True,
        help_text="Use your college email (ending with @svecw.edu.in)"
    )

    class Meta:
        model = User
        fields = ('username', 'full_name', 'email', 'password1', 'password2')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("Email is required.")
        if not email.lower().endswith('@svecw.edu.in'):
            raise forms.ValidationError("Only college email addresses ending with @svecw.edu.in are allowed.")
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email