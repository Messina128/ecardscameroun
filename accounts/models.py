from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from .manager import UserManager

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)

    # Champs optionnels (peuvent être ajoutés plus tard)
    first_name = models.CharField(max_length=50, blank=True)  # facultatif
    last_name = models.CharField(max_length=50, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    place_of_birth = models.CharField(max_length=100, blank=True)
    cni_number = models.CharField(max_length=50, blank=True)
    cni_expiration_date = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=200, blank=True)
    profession = models.CharField(max_length=100, blank=True)
    nationality = models.CharField(max_length=50, blank=True)

    # Photos optionnelles
    profile_photo = models.ImageField(upload_to="profiles/", null=True, blank=True)
    selfie_photo = models.ImageField(upload_to="selfies/", null=True, blank=True)
    cni_front = models.ImageField(upload_to="cni_fronts/", null=True, blank=True)
    cni_back = models.ImageField(upload_to="cni_backs/", null=True, blank=True)
    cni_with_user_photo = models.ImageField(upload_to="cni_with_user/", null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [ "phone_number"]

    objects = UserManager()
    def is_profile_complete(self):
        return all([
            self.first_name,
            self.last_name,
            self.date_of_birth,
            self.place_of_birth,
            self.cni_number,
            self.cni_expiration_date,
            self.address,
            self.profile_photo,
            self.cni_with_user_photo,
            self.cni_front,
            self.cni_back,
        ])
    def __str__(self):
        return self.email
