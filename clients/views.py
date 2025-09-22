# accounts/views.py
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required 
from accounts.models import User
from clients.blockchains import BlockchainTransaction
from .models import VoterCardRequest
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import VoterCardRequest
import uuid

#@staff_member_required
def admin_dashboard(request):
    """Dashboard admin complet (stats + listes + blockchain)"""
    # Stats globales
    total_users = User.objects.count()
    total_requests = VoterCardRequest.objects.count()
    accepted_requests = VoterCardRequest.objects.filter(status='accepted').count()
    rejected_requests = VoterCardRequest.objects.filter(status='rejected').count()
    submitted_requests = VoterCardRequest.objects.filter(status='submitted').count()

    # Listes filtrées
    requests_submitted = VoterCardRequest.objects.filter(status='submitted').select_related('user')
    requests_accepted = VoterCardRequest.objects.filter(status='accepted').select_related('user')
    requests_rejected = VoterCardRequest.objects.filter(status='rejected').select_related('user')

    # Comptes créés
    users = User.objects.all()

    # Transactions blockchain récentes
    blockchain_txs = BlockchainTransaction.objects.all().order_by('-timestamp')[:20]

    context = {
        'total_users': total_users,
        'total_requests': total_requests,
        'accepted_requests': accepted_requests,
        'rejected_requests': rejected_requests,
        'submitted_requests': submitted_requests,
        'requests_submitted': requests_submitted,
        'requests_accepted': requests_accepted,
        'requests_rejected': requests_rejected,
        'users': users,
        'blockchain_txs': blockchain_txs,
    }
    return render(request, 'clients/dashboard_admin.html', context)


import uuid
from io import BytesIO
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.contrib import messages
from django.core.files.base import ContentFile
import qrcode
import hashlib
from .models import VoterCardRequest

def admin_request_detail(request, pk):
    voter_request = get_object_or_404(VoterCardRequest, pk=pk)
    user = request.user
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'reject':
            reason = request.POST.get('rejection_reason')
            if not reason:
                messages.error(request, "Vous devez spécifier le motif du refus.")
            else:
                # Créer une transaction de rejet
                reason_hash = hashlib.sha256(reason.encode('utf-8')).hexdigest()
                tx = BlockchainTransaction.objects.create(
                    action='request_rejected',
                    user=voter_request.user,
                    admin=request.user,
                    reason_hash=reason_hash
                )

                # Mettre à jour la demande
                voter_request.status = 'rejected'
                voter_request.rejection_reason = reason
                voter_request.validated_at = timezone.now()
                voter_request.validated_by = request.user
                voter_request.blockchain_tx_id = tx.id
                voter_request.save()

                messages.success(request, "Demande rejetée avec succès.")
                return redirect('clients:admin_dashboard')

        elif action == 'accept':
            # Générer un identifiant unique
            identifier = str(uuid.uuid4())

            # Préparer le contenu du QR Code
            qr_data = {
                'user_email': voter_request.user.email,
                'card_identifier': identifier,
                'validated_at': str(timezone.now()),
                'validated_by': f"{request.user.first_name} {request.user.last_name}",
            }

            # Créer une transaction d'acceptation
            tx = BlockchainTransaction.objects.create(
                action='request_accepted',
                user=voter_request.user,
                admin=request.user,
            )

            # Génération du QR Code image
            img = qrcode.make(qr_data)
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            file_name = f"qr_{identifier}.png"

            voter_request.qr_code_image.save(file_name, ContentFile(buffer.getvalue()))
            transaction = BlockchainTransaction.objects.all()
            # Mettre à jour la demande
            voter_request.status = 'accepted'
            voter_request.card_identifier = identifier
            voter_request.validated_at = timezone.now()
            voter_request.validated_by = request.user
            voter_request.blockchain_tx_id = tx.id
            voter_request.save()

            messages.success(request, "Demande acceptée et carte générée avec succès.")
            return redirect('clients:admin_dashboard')

    return render(request, 'clients/detail_request.html', {
        'voter_request': voter_request,
        'user': user
    })



@staff_member_required
def admin_list_rejected_requests(request):
    """Lister toutes les demandes rejetées avec tri par date de validation"""
    requests_rejected = VoterCardRequest.objects.filter(status='rejected').select_related('user').order_by('-validated_at')
    context = {
        'requests_rejected': requests_rejected,
    }
    return render(request, 'clients/demande_rejeter.html', context)
  


@staff_member_required
def admin_list_accepted_requests(request):
    """Lister toutes les demandes acceptées avec tri par date de validation"""
    requests_accepted = VoterCardRequest.objects.filter(status='accepted').select_related('user').order_by('-validated_at')
    context = {
        'requests_accepted': requests_accepted,
    }
    return render(request, 'clients/demande_accepter.html', context)

@staff_member_required
def admin_list_submitted_requests(request):
    """Lister toutes les demandes en cours (soumis)"""
    requests_submitted = VoterCardRequest.objects.filter(status='submitted').select_related('user')
    return render(request, 'accounts/admin_submitted_requests.html', {'requests_submitted': requests_submitted})



@staff_member_required
def admin_list_users(request):
    """Lister tous les comptes créés"""
    users = User.objects.all().select_related()
    context = {
        'users': users,
    }
    return render(request, 'clients/list_users.html', context)

def admin_blockchain_transactions(request):
    """Lister toutes les transactions blockchain"""
    transactions = BlockchainTransaction.objects.all().order_by('-timestamp')
    return render(request, 'clients/admin_blockchain.html', {'transactions': transactions})