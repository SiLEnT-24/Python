#write your program logics here 
from django.shortcuts import render,redirect
#for call models
from . import models
#for logout
from django.contrib.auth import logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.http import HttpResponseForbidden

#for file downloading
from django.http import FileResponse,Http404
import os
from django.core.files.storage import default_storage
from .auth_utils import verify_user_password

def sessioncheck_middleware(get_response):
 def middleware(request):
    path = request.path
    admin_paths = ("/adminhome/", "/studentslist/", "/pendinglist/", "/solution/")
    student_paths = ("/studenthome/", "/updateprofile/", "/viewsolution/", "/addassignment/")
    if path.startswith("/portal/") or path.startswith(admin_paths + student_paths) or path.startswith("/download/") or path == "/logout1/":
        user_id = request.session.get("user_id")
        emailid = request.session.get("emailid")
        filters = {"pk": user_id} if user_id else {"emailid": emailid}
        user = models.mstuser1.objects.filter(is_active=True, **filters).first() if emailid or user_id else None
        if user is None:
            request.session.flush()
            return redirect("/login/")
        request.portal_user = user
        request.session["user_id"] = user.pk
        request.session["emailid"] = user.emailid
        request.session["role"] = user.role
        if path.startswith(admin_paths) and user.role != "admin":
            return HttpResponseForbidden("You do not have access to this page.")
        if path.startswith(student_paths) and user.role != "student":
            return HttpResponseForbidden("You do not have access to this page.")
    return get_response(request)
 return middleware 

def home(request):
    return render(request,"masterpage.html")

def about(request):
    return render(request,"about.html")

def register(request):
    if request.method=="GET":
     return render(request,"register.html",{"msg":""})
    else: #post method
     name=request.POST.get("name", "").strip()
     mobile=request.POST.get("mobile", "").strip()
     emailid=request.POST.get("emailid", "").strip().lower()
     pwd=request.POST.get("pwd", "")
     try:
      if not name or len(name) > 30:
       raise ValidationError("Enter a name of 1 to 30 characters.")
      if not mobile.isdigit() or len(mobile) != 10:
       raise ValidationError("Enter a valid 10 digit mobile number.")
      EmailValidator()(emailid)
      if models.mstuser1.objects.filter(emailid__iexact=emailid).exists():
       raise ValidationError("Email ID already registered.")
      validate_password(pwd)
     except ValidationError as exc:
      return render(request, "register.html", {"msg": " ".join(exc.messages)})
     res=models.mstuser1(
         name=name,
         mobile=mobile,
         emailid=emailid,
         pwd=make_password(pwd),
         role="student",
         is_active=True,
     )
     res.save()
     return render(request,"register.html",{"msg":"Profile created. You can now sign in."})

def contact(request):
    return render(request,"contact.html")

def login(request):
    if(request.method=="GET"):
     return render(request,"login.html",{"msg":""})
    else:
     emailid=request.POST.get("emailid", "").strip().lower()
     pwd=request.POST.get("pwd", "")
     user=models.mstuser1.objects.filter(emailid__iexact=emailid, is_active=True).first()
     if user and verify_user_password(user, pwd):
        request.session.cycle_key()
        request.session["user_id"]=user.pk
        request.session["role"]=user.role
        request.session["emailid"]=user.emailid
        request.session["name"]=user.name
        from portal.models import ActivityLog
        ActivityLog.objects.create(actor=user, action="Signed in")
        if user.role=="admin":
           return redirect("/portal/admin/dashboard/")
        if user.role=="student":
           return redirect("/portal/student/dashboard/")
     return render(request,"login.html",{"msg":"Invalid email or password, or this account is inactive."})
     
def adminhome(request):
    return redirect("/portal/admin/dashboard/")

def logout1(request):
   user = getattr(request, "portal_user", None)
   if user:
      from portal.models import ActivityLog
      ActivityLog.objects.create(actor=user, action="Signed out")
   logout(request)
   return redirect("/")

def studentslist(request):
   return redirect("/portal/admin/students/")

def studenthome(request):
    return redirect("/portal/student/dashboard/")

def addassignment(request):
   return redirect("/portal/student/assignments/")


def pendinglist(request):
   return redirect("/portal/admin/assignments/")

def solution(request):
   return redirect("/portal/admin/assignments/")

def download_file(request, filename):
    user = request.portal_user
    if os.path.basename(filename) != filename or "/" in filename or "\\" in filename or filename.startswith("."):
        raise Http404("File not found")
    owns_assignment = models.assignment.objects.filter(filename=filename).exists()
    owns_solution = models.trnassignment.objects.filter(solutionfile=filename).exists()
    if user.role != "admin":
        owns_assignment = models.assignment.objects.filter(
            filename=filename,
            emailid=user.emailid,
        ).exists()
        owns_solution = models.trnassignment.objects.filter(
            solutionfile=filename,
            emailid=user.emailid,
        ).exists()
    if not owns_assignment and not owns_solution:
        raise Http404("File not found")
    try:
        stream = default_storage.open(filename, "rb")
    except FileNotFoundError as exc:
        raise Http404("File not found") from exc
    return FileResponse(stream, as_attachment=True, filename=os.path.basename(filename))

def viewsolution(request):
     return redirect("/portal/student/dashboard/")

def updateprofile(request):
   return redirect("/portal/profile/")

