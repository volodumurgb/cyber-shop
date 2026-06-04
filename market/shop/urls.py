from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'), # Пусті лапки означають головну сторінку (корінь сайту)
]