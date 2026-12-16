from django.urls import path
from django1.urls import urlpatterns as original
from . import views
urlpatterns = [
    path('plus/', views.dashboard),
    path('plus/a/<int:no>/', views.detail),
    path('plus/notices/', views.notices),
] + original
