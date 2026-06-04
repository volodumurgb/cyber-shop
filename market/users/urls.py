from django.urls import path
from django.contrib.auth import views as auth_views # Вбудовані в'юхи Django
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    
    # Готові шляхи для логіну та виходу
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='catalog'), name='logout'),
]