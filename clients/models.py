# accounts/models.py
import uuid
from django.db import models
from django.conf import settings

class VoterCardRequest(models.Model):
    STATUS_CHOICES = [
        ('submitted', 'Soumis'),
        ('accepted', 'Accepté'),
        ('rejected', 'Rejeté'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='voter_card_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    rejection_reason = models.TextField(blank=True, null=True)
    validated_at = models.DateTimeField(blank=True, null=True)
    validated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, related_name='validated_cards', on_delete=models.SET_NULL)

    # Pour le QR Code et identifiant unique
    card_identifier = models.CharField(max_length=100, blank=True, null=True)
    qr_code_image = models.ImageField(upload_to='qrcodes/', blank=True, null=True)

    blockchain_tx_id = models.CharField(max_length=255, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Demande {self.id} - {self.user.email}"
