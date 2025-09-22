from django.urls import path
from . import views


app_name = "accounts"
urlpatterns = [
    path('auth/', views.auth_view, name='auth'),  # si tu as une vue auth
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/update/", views.update_profile, name="update_profile"),
    path('blockchain/' , views.blockchain_dashboard , name='blockchaindash'),
    path("logout/", views.logout_view, name="logout"),
    path('submit-voter-card/', views.submit_voter_card_request, name='submit_voter_card_request'),
    path('card/', views.my_voter_card , name='card_visualisation'),
    path('admin_login/', views.admin_login_view , name='admin_login')
]
