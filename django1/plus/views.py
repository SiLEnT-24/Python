import datetime, json, urllib.request
from django import forms
from django.conf import settings
from django.db.models import Avg, Q
from django.http import Http404
from django.shortcuts import render, redirect
from django1.models import assignment, mstuser1
from .models import Detail, Feedback, Message, Notice

class MetaForm(forms.ModelForm):
    class Meta:
        model = Detail
        exclude = ['assignmentno']
        widgets = {'due': forms.DateInput(attrs={'type': 'date'})}

class FeedbackForm(forms.ModelForm):
    marks = forms.IntegerField(min_value=0, max_value=100)
    class Meta:
        model = Feedback
        fields = ['marks', 'text']

def login_needed(view):
    def wrapped(request, *a, **kw):
        if not request.session.get('emailid'):
            return redirect('/login/')
        request.admin = request.session.get('role') == 'admin'
        request.me = 'admin' if request.admin else request.session['emailid']
        return view(request, *a, **kw)
    return wrapped

def mine(request):
    qs = assignment.objects.all()
    return qs if request.admin else qs.filter(emailid=request.me)

def notes(request):
    q = Q(to=request.me)
    if not request.admin:
        q |= Q(to='')
    return Notice.objects.filter(q).order_by('-created')[:15]

@login_needed
def dashboard(request):
    items = list(mine(request).order_by('-assignmentno'))
    ids = [a.pk for a in items]
    meta = {m.assignmentno: m for m in Detail.objects.filter(assignmentno__in=ids)}
    reviews = Feedback.objects.filter(assignmentno__in=ids)
    reviewed = set(reviews.values_list('assignmentno', flat=True))
    today = datetime.date.today()
    for a in items:
        a.m = meta.get(a.pk)
        a.state = 'Completed' if a.pk in reviewed else ('Solved' if a.status1 == 'Solved' else 'Pending')
    counts = {s: sum(a.state == s for a in items) for s in ('Pending', 'Solved', 'Completed')}
    upcoming = sorted((a for a in items if a.state == 'Pending' and a.m and a.m.due
                       and a.m.due <= today + datetime.timedelta(days=7)), key=lambda a: a.m.due)
    q, state, pri = (request.GET.get(k, '').strip() for k in ('q', 'state', 'priority'))
    rows = [a for a in items
            if (not q or q.lower() in f"{a.assigntitle} {a.emailid} {a.m.subject if a.m else ''} {a.m.category if a.m else ''}".lower())
            and (not state or a.state == state)
            and (not pri or (a.m.priority if a.m else 'Medium') == pri)]
    # performance: average of every review per assignment
    owner = {a.pk: a.emailid if request.admin else a.assigntitle for a in items}
    scores = {}
    for r in reviews.values('assignmentno').annotate(avg=Avg('marks')):
        scores.setdefault(owner[r['assignmentno']], []).append(r['avg'])
    return render(request, 'plus/dashboard.html', {
        'rows': rows, 'total': len(items), 'counts': counts, 'upcoming': upcoming, 'today': today,
        'students': mstuser1.objects.filter(role='student').count() if request.admin else None,
        'status_data': counts,
        'score_data': {k: round(sum(v) / len(v), 1) for k, v in scores.items()},
        'notices': notes(request), 'q': q, 'state': state, 'pri': pri,
        'unread': Message.objects.filter(recipient=request.me, read=False),
    })

def ask_ai(title, question):
    if not settings.AI_KEY:
        return 'The AI assistant is not set up. Set ANTHROPIC_API_KEY and restart the server.'
    body = {'model': settings.AI_MODEL, 'max_tokens': 1500,
            'system': 'You are a study tutor. Explain concepts, give hints and suggest learning resources. Guide the student instead of writing the finished assignment.',
            'messages': [{'role': 'user', 'content': f'Assignment: {title}\nQuestion: {question}'}]}
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', json.dumps(body).encode(), {
        'x-api-key': settings.AI_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return ''.join(b.get('text', '') for b in json.load(r)['content'])
    except Exception:
        return 'The AI service could not be reached. Try again shortly.'

@login_needed
def detail(request, no):
    a = mine(request).filter(pk=no).first()
    if not a:
        raise Http404
    meta = Detail.objects.filter(assignmentno=no).first() or Detail(assignmentno=no)
    mf, ff = MetaForm(instance=meta), FeedbackForm()
    answer = question = ''
    if request.method == 'POST':
        act = request.POST.get('act')
        if act == 'meta':
            mf = MetaForm(request.POST, instance=meta)
            if mf.is_valid():
                mf.save()
                return redirect(request.path)
        elif act == 'feedback' and request.admin:
            ff = FeedbackForm(request.POST)
            if ff.is_valid():
                f = ff.save(commit=False)
                f.assignmentno = no
                f.save()
                Notice.objects.create(to=a.emailid, text=f'Feedback available for {a.assigntitle}')
                return redirect(request.path)
        elif act in ('message', 'ai'):
            text = request.POST.get('text', '').strip()[:2000]
            if text and act == 'message':
                Message.objects.create(assignmentno=no, sender=request.me, text=text,
                                       recipient=a.emailid if request.admin else 'admin')
                return redirect(request.path)
            if text:
                question, answer = text, ask_ai(a.assigntitle, text)
    Message.objects.filter(assignmentno=no, recipient=request.me).update(read=True)
    return render(request, 'plus/detail.html', {
        'a': a, 'mf': mf, 'ff': ff, 'question': question, 'answer': answer,
        'history': Feedback.objects.filter(assignmentno=no).order_by('-created'),
        'thread': Message.objects.filter(assignmentno=no).order_by('created'),
        'solutions': __import__('django1.models').models.trnassignment.objects.filter(assignmentno=no),
    })

@login_needed
def notices(request):
    if request.method == 'POST' and request.admin:
        text = request.POST.get('text', '').strip()[:300]
        if text:
            Notice.objects.create(text=text)
        return redirect(request.path)
    return render(request, 'plus/notices.html', {'notices': notes(request)})
