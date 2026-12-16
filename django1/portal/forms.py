from pathlib import Path

from django import forms
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from django1.auth_utils import verify_user_password
from django1.models import mstuser1

from .models import (
    AssignmentDetail,
    Notification,
    PublishedAssignment,
    SubmissionEvaluation,
)


ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".doc", ".docx", ".zip"}
MAX_UPLOAD_SIZE = 10 * 1024 * 1024


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css_class = "form-check-input"
            elif isinstance(widget, forms.Select):
                css_class = "form-select"
            else:
                css_class = "form-control"
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {css_class}".strip()


def validate_upload(upload):
    if upload and upload.size > MAX_UPLOAD_SIZE:
        raise ValidationError("Files must be 10 MB or smaller.")
    if upload and Path(upload.name).suffix.lower() not in ALLOWED_UPLOAD_EXTENSIONS:
        raise ValidationError("Upload a PDF, DOC, DOCX, or ZIP file.")
    return upload


class StudentCreateForm(StyledFormMixin, forms.ModelForm):
    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput,
        help_text="Use at least 8 characters.",
    )

    class Meta:
        model = mstuser1
        fields = ["name", "mobile", "emailid"]

    def clean_emailid(self):
        email = self.cleaned_data["emailid"].strip().lower()
        if mstuser1.objects.filter(emailid__iexact=email).exists():
            raise ValidationError("A student with this email already exists.")
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data["mobile"].strip()
        if not mobile.isdigit() or len(mobile) != 10:
            raise ValidationError("Enter a valid 10 digit mobile number.")
        return mobile

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def save(self, commit=True):
        student = super().save(commit=False)
        student.emailid = self.cleaned_data["emailid"]
        student.pwd = make_password(self.cleaned_data["password"])
        student.role = "student"
        student.is_active = True
        if commit:
            student.save()
        return student


class StudentEditForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = mstuser1
        fields = ["name", "mobile", "emailid"]

    def clean_emailid(self):
        email = self.cleaned_data["emailid"].strip().lower()
        duplicate = mstuser1.objects.filter(emailid__iexact=email).exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise ValidationError("Another account already uses this email.")
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data["mobile"].strip()
        if not mobile.isdigit() or len(mobile) != 10:
            raise ValidationError("Enter a valid 10 digit mobile number.")
        return mobile


class ProfileForm(StudentEditForm):
    pass


class PasswordChangeForm(StyledFormMixin, forms.Form):
    current_password = forms.CharField(widget=forms.PasswordInput)
    new_password = forms.CharField(min_length=8, widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_current_password(self):
        password = self.cleaned_data["current_password"]
        if not verify_user_password(self.user, password, upgrade_legacy=False):
            raise ValidationError("Current password is incorrect.")
        return password

    def clean_new_password(self):
        password = self.cleaned_data["new_password"]
        validate_password(password, self.user)
        return password

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("new_password") != cleaned.get("confirm_password"):
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned

    def save(self):
        self.user.pwd = make_password(self.cleaned_data["new_password"])
        self.user.save(update_fields=["pwd"])


class AssignmentForm(StyledFormMixin, forms.ModelForm):
    description = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={"rows": 4}))

    class Meta:
        model = PublishedAssignment
        fields = ["title", "description", "due_date", "resource_file", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_resource_file(self):
        return validate_upload(self.cleaned_data.get("resource_file"))


class AssignmentDetailForm(StyledFormMixin, forms.ModelForm):
    instructions = forms.CharField(
        required=False,
        max_length=5000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    class Meta:
        model = AssignmentDetail
        fields = ["subject", "category", "priority", "instructions"]
        widgets = {"instructions": forms.Textarea(attrs={"rows": 3})}


class SubmissionForm(StyledFormMixin, forms.Form):
    file = forms.FileField()
    description = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def clean_file(self):
        return validate_upload(self.cleaned_data["file"])


class EvaluationForm(StyledFormMixin, forms.ModelForm):
    solution_file = forms.FileField(required=False, label="Solution file")
    feedback = forms.CharField(required=False, max_length=2000, widget=forms.Textarea(attrs={"rows": 4}))
    marks = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=100,
        max_digits=5,
        decimal_places=2,
    )

    class Meta:
        model = SubmissionEvaluation
        fields = ["status", "marks", "feedback"]
        widgets = {"feedback": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("status") in {"Rejected", "Resubmit"} and not cleaned.get("feedback", "").strip():
            self.add_error("feedback", "Add feedback explaining the decision.")
        return cleaned

    def clean_solution_file(self):
        return validate_upload(self.cleaned_data.get("solution_file"))


class NotificationForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Notification
        fields = ["title", "message", "audience", "recipient"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipient"].queryset = mstuser1.objects.filter(
            role="student",
            is_active=True,
        ).order_by("name")
        self.fields["recipient"].required = False

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("audience") == "user" and not cleaned.get("recipient"):
            self.add_error("recipient", "Select an active student.")
        if cleaned.get("audience") != "user":
            cleaned["recipient"] = None
        return cleaned
