#write your program logics here 
from django.shortcuts import render
#for call models 
from . import models

def home(request):
    return render(request,"masterpage.html")

def about(request):
    return render(request,"about.html")

def register(request):
    if request.method=="GET":
        return render(request,"register.html")
    else: #post method
        name=request.POST.get("name")
        mobile=request.POST.get("mobile")
        email=request.POST.get("email")
        pwd=request.POST.get("pwd")
        models.mstuser1.objects.create(
            name=name,
            mobile=mobile,
            email=email,
            pwd=pwd,
            role="User",
        )
    return render(request,"register.html")

def contact(request):
    return render(request,"contact.html")

def login(request):
    if request.method=="GET":
        return render(request,"login.html")
    else: #post method
        email=request.POST.get("email")
        pwd=request.POST.get("pwd")
        result = models.mstuser1.objects.filter(email=email, pwd=pwd).first()
        if result:
            msg="Login Success"
            role=result.role
            name=result.name
            request.session["email"]=email
            request.session["role"]=role
            request.session["name"]=name
        else:
            msg="Login Failed"
        return render(request,"login.html",{"msg":msg})