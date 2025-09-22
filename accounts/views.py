from django.shortcuts import render, redirect 
from django.contrib import messages
from django.contrib.auth import login, authenticate
from .forms import UserRegisterForm, UserLoginForm , UserProfileForm ,UserCreationForm
from .models import User
from django.http import JsonResponse
from clients.models import VoterCardRequest
from django.urls import reverse
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from .services.blockchain import blockchain

def auth_view(request):
    login_form = UserLoginForm(request, data=request.POST or None)
    register_form = UserRegisterForm(request.POST or None)

    if request.method == "POST":

        # ================= LOGIN =================
        if "login" in request.POST:
            email = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                return redirect("accounts:dashboard")
            else:
                messages.error(request, "Email ou mot de passe incorrect.")

        # =============== REGISTER =================
        elif "register" in request.POST:
            email = request.POST.get("email")
            phone_number = request.POST.get("phone_number")
            password1 = request.POST.get("password1")
            password2 = request.POST.get("password2")

            if password1 != password2:
                messages.error(request, "Les mots de passe ne correspondent pas.")
            elif User.objects.filter(email=email).exists():
                messages.error(request, "Un utilisateur avec cet email existe déjà.")
            else:
                user = User.objects.create_user(
                    email=email,
                    phone_number=phone_number,
                    password=password1
                )

                # Enregistrer la création dans la blockchain
                blockchain.new_transaction(user_email=user.email)
                last_proof = blockchain.last_block['proof']
                proof = blockchain.proof_of_work(last_proof)
                blockchain.new_block(proof)

                login(request, user)
                messages.success(request, "Compte créé avec succès !")
                return redirect("accounts:dashboard")

    return render(request, "accounts/auth.html", {
        "login_form": login_form,
        "register_form": register_form,
        "blockchain": blockchain  # Pour affichage si besoin dans template
    })

def blockchain_dashboard(request):
    chain = blockchain.chain
    return render(request, "accounts/blockchain_dashboard.html", {"chain": chain})


def dashboard(request):
    print(request.user.is_profile_complete())
    user = request.user
    statut = VoterCardRequest.objects.filter(user=user).first().status if VoterCardRequest.objects.filter(user=user).exists() else None
    
    return render(request, "accounts/dashboard.html", {
        "user": request.user,
        "profile_complete": request.user.is_profile_complete(),
        "voter_card_request": statut
    })

@login_required
def update_profile(request):
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour avec succès.")
            return redirect("accounts:dashboard")
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, "accounts/profile_form.html", {"form": form})

@login_required
def logout_view(request):
    logout(request)
    return redirect("accounts:auth")

@login_required
def submit_voter_card_request(request):
    """
    Met à jour le statut de la demande de carte d'électeur à 'soumis'.
    """
    if request.method == 'POST':
        user = request.user
        # Vérifiez d'abord si le profil est complet pour éviter les erreurs
        if not user.is_profile_complete():
            messages.error(request, "Veuillez d'abord compléter votre profil.")
            return redirect(reverse('dashboard_view'))

        # Met à jour le statut de la demande
        if VoterCardRequest.objects.filter(user=user).exists():
            messages.error(request, "Vous avez déjà une demande en cours.")
            return redirect(reverse('dashboard_view'))
        
        VoterCardRequest.objects.create(
            user=user,
            status='submitted'
        )

        # Envoie un message de succès
        messages.success(request, "Votre demande a été soumise avec succès. Veuillez patienter pour la validation.")

        # Renvoie une réponse JSON pour la requête AJAX du frontend
        return JsonResponse({'status': 'success', 'message': 'Demande soumise.'})
    
    # Gère les requêtes GET ou autres méthodes non autorisées
    return JsonResponse({'status': 'error', 'message': 'Méthode non autorisée.'}, status=405)


@login_required
def my_voter_card(request):
    """
    Affiche la carte électorale digitale (si acceptée)
    ou le statut de la demande.
    """
    # Récupère la dernière demande de l'utilisateur
    voter_request = VoterCardRequest.objects.filter(user=request.user).order_by('-created_at').first()

    if not voter_request:
        context = {
            'status': None,
            'message': "Vous n'avez pas encore fait de demande de carte électorale."
        }
    else:
        if voter_request.status == 'accepted':
            context = {
                'status': 'accepted',
                'voter_request': voter_request,  # tu peux y stocker le PDF, QR code, etc.
                'message': "Votre carte électorale est disponible."
            }
        elif voter_request.status == 'rejected':
            context = {
                'status': 'rejected',
                'reason': voter_request.rejection_reason,
                'message': "Votre demande a été rejetée."
            }
        else:  # submitted
            context = {
                'status': 'submitted',
                'message': "Votre demande est en cours de traitement."
            }
    
    return render(request, 'accounts/electoral_card.html', context)



def admin_login_view(request):
    """Authentification avec redirection pour staff/admin."""
    if request.method == "POST":
        email = request.POST.get("email")  # Assurez-vous que le champ du formulaire est nommé 'email'
        password = request.POST.get("password")

        # Vérifier que les champs ne sont pas vides
        if not email or not password:
            messages.error(request, "Veuillez fournir un email et un mot de passe.")
            return render(request, "accounts/login.html")

      
        user = authenticate(request, username=email, password=password)
        if user is None:
            messages.error(request, "Email ou mot de passe incorrect.")
            return render(request, "accounts/login.html")

        # Vérifier si le compte est actif
        if not user.is_active:
            messages.error(request, "Votre compte est désactivé.")
            return render(request, "accounts/login.html")

        # Vérifier les permissions
        if user.is_staff or user.is_superuser:  # Retirez is_admin si non défini
            login(request, user)
            return redirect("clients:admin_dashboard")
        else:
            messages.error(request, "Vous n'êtes pas autorisé à accéder à cette section.")
            return render(request, "accounts/login.html")

    return render(request, "accounts/admin_login.html")
