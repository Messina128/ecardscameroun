# accounts/models.py
import hashlib
from django.db import models
from django.conf import settings

class BlockchainTransaction(models.Model):
    ACTION_CHOICES = [
        ('request_submitted', 'Demande soumise'),
        ('request_accepted', 'Demande acceptée'),
        ('request_rejected', 'Demande rejetée'),
    ]

    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blockchain_transactions'
    )
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_transactions'
    )
    reason_hash = models.CharField(max_length=256, blank=True, null=True)
    previous_hash = models.CharField(max_length=256, blank=True, null=True)
    current_hash = models.CharField(max_length=256, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Calcul du hash courant
        data = f"{self.action}{self.user_id}{self.admin_id}{self.reason_hash}{self.timestamp}{self.previous_hash}"
        self.current_hash = hashlib.sha256(data.encode('utf-8')).hexdigest()

        # Calcul du hash précédent si non fourni
        if not self.previous_hash:
            last_tx = BlockchainTransaction.objects.order_by('-id').first()
            self.previous_hash = last_tx.current_hash if last_tx else '0' * 64

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_action_display()} pour {self.user.email} à {self.timestamp}"
