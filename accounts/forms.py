from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class UserRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "email", "phone_number", "first_name", "password",
        ]

class UserLoginForm(AuthenticationForm):
    class Meta:
        fields =[
            "email","password"
        
        ]


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "phone_number", "first_name", "last_name",
            "address", "profession", "nationality", "profile_photo"
        ]
# accounts/forms.py


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "first_name", "last_name", "date_of_birth", "place_of_birth",
            "cni_number", "cni_expiration_date", "address",
            "profession", "nationality",
            "profile_photo", "selfie_photo", "cni_front", "cni_back", "cni_with_user_photo"
        ]
