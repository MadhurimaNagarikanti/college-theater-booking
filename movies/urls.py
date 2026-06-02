# movies/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('screenings/', views.screenings_list, name='screenings_list'),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('admin-login/', views.admin_login, name='admin_login'),
    
    path('toggle-interest/<int:pk>/', views.toggle_interest, name='toggle_interest'),
    path('purchase/<int:pk>/', views.purchase_ticket, name='purchase_ticket'),
    path('payment-success/<int:pk>/', views.payment_success, name='payment_success'),

]
