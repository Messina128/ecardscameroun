from django.urls import path    
from . import views


app_name = "clients"

urlpatterns = [
    path('admin/requests/<int:pk>/', views.admin_request_detail, name='detail_request'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
     path('admin/requests/rejected/', views.admin_list_rejected_requests, name='demande_rejeter'),
    path('admin/requests/accepted/', views.admin_list_accepted_requests, name='demande_valider'),
    path('admin/requests/submitted/', views.admin_list_submitted_requests, name='admin_submitted_requests'),
    path('admin/users/', views.admin_list_users, name='list_users'),
    path('admin/blockchain/', views.admin_blockchain_transactions, name='admin_blockchain'),
]