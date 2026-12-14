"""
URL configuration for django1 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
#for connect view to url
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('register/', views.register, name='register'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login, name='login'),
    path('admin/', views.admin, name='admin_dashboard'),
    path('django-admin/', admin.site.urls),
    path('logout1/', views.logout1, name='logout'),
    path('studentlist/', views.studentList, name='student_list'),
    path('student/', views.student, name='student_dashboard'),
    path('addassignment/', views.addassignment, name='add_assignment'),
    path('pendinglist/', views.pendinglist, name='pending_list'),
    path('solution/<int:assignment_name>/', views.solution, name='solution'),
    path('download/<path:filename>/', views.download_file, name='download_file'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
