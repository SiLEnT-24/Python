#write your program logics here 
from django.shortcuts import render

def home(request):
    return render(request,"masterpage.html")

def about(request):
    return render(request,"about.html")

def register(request):
    return render(request,"register.html")

def contact(request):
    return render(request,"contact.html")

def login(request):
    return render(request,"login.html")