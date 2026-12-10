#write your program logics here 
from django.shortcuts import render, redirect
#for call models 
from . import models
#for logout
from django.contrib.auth import logout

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
            role="student",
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
            role=(result.role or "student").strip().lower()
            name=result.name
            if role in ("user", "student"):
                role="student"
                if result.role != "student":
                    result.role="student"
                    result.save(update_fields=["role"])
            request.session["email"]=email
            request.session["role"]=role
            request.session["name"]=name

            if role == "admin":
                return redirect("/admin/")
            if role == "student":
                return redirect("/student/")
            return redirect("/")
        else:
            msg="Login Failed"
        return render(request,"login.html",{"msg":msg})

def admin(request):
    role=request.session.get("role")
    if role != "admin":
        return redirect("/login/")
    return render(request,"admin.html",{"role":role.capitalize()})

def logout1(request):
    logout(request)
    return redirect("/")

def studentList(request):
    role=request.session.get("role")
    if role != "admin":
        return redirect("/login/")
    result=models.mstuser1.objects.filter(role__iexact="student")
    return render(request,"studentlist.html",{"result":result})

def student(request):
    role=request.session.get("role")
    if role != "student":
        return redirect("/login/")
    email=request.session.get("email")
    user=models.mstuser1.objects.filter(email=email).first()
    if user is None:
        return redirect("/login/")
    assignments=models.assignment.objects.filter(email__iexact=user.email).order_by("submitdate")
    return render(request,"student.html",{"user":user, "assignments":assignments})