"""Extra protection, active only with plus.settings. Original files stay as they are."""
import os
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django1.models import assignment, trnassignment

ADMIN = ('/studentslist/', '/pendinglist/', '/solution/')
STUDENT = ('/addassignment/', '/viewsolution/', '/studenthome/')
TYPES = {'.pdf', '.doc', '.docx', '.txt', '.zip', '.png', '.jpg', '.jpeg'}

class Guard:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        p, role = request.path, request.session.get('role')
        email = request.session.get('emailid')
        if p.startswith(ADMIN + STUDENT + ('/download/', '/adminhome/', '/updateprofile/')):
            if not email:
                return redirect('/login/')
            if (p.startswith(ADMIN + ('/adminhome/',)) and role != 'admin') or (p.startswith(STUDENT) and role != 'student'):
                return HttpResponseForbidden('You do not have access to this page.')
        if p.startswith('/download/'):
            name = p[len('/download/'):].rstrip('/')
            if '/' in name or '\\' in name or name.startswith('.'):
                return HttpResponseForbidden('Invalid file name.')
            own = (assignment.objects.filter(filename=name, emailid=email).exists()
                   or trnassignment.objects.filter(solutionfile=name, emailid=email).exists())
            if role != 'admin' and not own:
                return HttpResponseForbidden('This file is not yours.')
        if request.method == 'POST':
            if p == '/updateprofile/' and request.POST.get('emailid') != email:
                return HttpResponseForbidden('You can only update your own profile.')
            if p in ('/addassignment/', '/solution/'):
                for f in request.FILES.values():
                    if f.size > 5 * 1024 * 1024 or os.path.splitext(f.name)[1].lower() not in TYPES:
                        return HttpResponseForbidden('Upload a PDF, Word, text, ZIP or image file up to 5 MB.')
        return self.get_response(request)
