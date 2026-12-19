#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TaskFlow project generator.

Run this single file to produce the complete, multi-folder Django project:

    python taskflow_generator.py

The generator writes every file (apps, templates, static assets, API,
docs) into a ``taskflow/`` directory next to itself, then verifies the
result and prints the commands needed to start the application.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT_NAME = "taskflow"
FORCE = "--force" in sys.argv

FILES: list = []


def add(relative_path: str, content: str) -> None:
    """Register one generated file (UTF-8, parents auto-created)."""
    FILES.append((relative_path, content.lstrip("\n")))


# ---------------------------------------------------------------------------
# 1. Project root files
# ---------------------------------------------------------------------------

add("manage.py", r'''
#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Is it installed and available on your "
            "PYTHONPATH environment variable? Did you forget to activate a "
            "virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
''')

add("requirements.txt", r'''
Django>=5.0,<6.0
djangorestframework>=3.15
django-filter>=24.0
Pillow>=10.0
python-dotenv>=1.0
''')

add(".env.example", r'''
# Copy this file to .env and adjust the values.
DEBUG=True
SECRET_KEY=change-me-to-a-long-random-string
ALLOWED_HOSTS=127.0.0.1,localhost
''')

add(".gitignore", r'''
# Python
__pycache__/
*.py[cod]
*.egg-info/
venv/
.venv/

# Django
*.log
db.sqlite3
staticfiles/
media/

# Environment
.env

# Editors / OS
.idea/
.vscode/
.DS_Store
''')

add("README.md", r'''
# TaskFlow

TaskFlow is a project and task management web application built with
Django and Django REST Framework. It features:

- Custom user accounts (registration, login, profile with avatar)
- Projects with memberships and per-project permissions
- Task management with statuses, priorities, due dates and comments
- A drag-and-drop Kanban board per project
- A personal dashboard with statistics and upcoming work
- In-app notifications when you are assigned a task
- A month calendar view of your tasks
- A JSON REST API (browsable) for projects, tasks, comments and notifications
- Responsive design with a light/dark theme toggle
- Full admin panel integration

## Quick start

    cd taskflow
    python -m venv venv

Activate the virtual environment:

    # Windows
    venv\Scripts\activate

    # macOS / Linux
    source venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Prepare the database and an admin account:

    python manage.py makemigrations
    python manage.py migrate
    python manage.py createsuperuser

Run the development server:

    python manage.py runserver

Then open http://127.0.0.1:8000/ in your browser.

## Optional configuration

Copy `.env.example` to `.env` and adjust `DEBUG`, `SECRET_KEY` and
`ALLOWED_HOSTS` if needed. The application works out of the box with
sensible development defaults.

## Project layout

    config/      Django project configuration (settings, root urls, handlers)
    accounts/    Custom user model, registration and profile
    projects/    Project models, views and forms
    tasks/       Task, comment and notification models, Kanban, calendar
    dashboard/   Personal dashboard and notification views
    api/         Django REST Framework serializers, views, permissions
    templates/   HTML templates
    static/      CSS and JavaScript assets
    media/       User-uploaded files (avatars)

## REST API

The API is served under `/api/` and requires an authenticated session:

    /api/projects/
    /api/tasks/?status=todo&project=1
    /api/comments/?task=1
    /api/notifications/
    /api/notifications/<id>/mark_read/

## Running the tests

    python manage.py test
''')

add("LICENSE", r'''
MIT License

Copyright (c) 2026 TaskFlow

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''')

# ---------------------------------------------------------------------------
# 2. config package
# ---------------------------------------------------------------------------

add("config/__init__.py", '')

add("config/settings.py", r'''
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / '.env')
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-dev-key-change-me')
DEBUG = os.getenv('DEBUG', 'True').lower() in ('1', 'true', 'yes')
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')
    if host.strip()
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'django_filters',
    'accounts',
    'projects',
    'tasks',
    'dashboard',
    'api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'config.context_processors.unread_notifications',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_USER_MODEL = 'accounts.User'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'accounts:login'
LOGIN_REDIRECT_URL = 'dashboard:home'
LOGOUT_REDIRECT_URL = 'accounts:login'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
}
''')

add("config/urls.py", r'''
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from config.views import error_403, error_404, error_500

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='dashboard:home', permanent=False)),
    path('accounts/', include('accounts.urls')),
    path('projects/', include('projects.urls')),
    path('tasks/', include('tasks.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler403 = 'config.views.error_403'
handler404 = 'config.views.error_404'
handler500 = 'config.views.error_500'
''')

add("config/views.py", r'''
from django.shortcuts import render


def error_403(request, exception=None):
    return render(request, 'errors/403.html', status=403)


def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)
''')

add("config/context_processors.py", r'''
def unread_notifications(request):
    if request.user.is_authenticated:
        count = request.user.notifications.filter(is_read=False).count()
        return {'unread_notifications': count}
    return {'unread_notifications': 0}
''')

add("config/wsgi.py", r'''
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
''')

add("config/asgi.py", r'''
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()
''')

# ---------------------------------------------------------------------------
# 3. accounts app
# ---------------------------------------------------------------------------

add("accounts/__init__.py", '')

add("accounts/apps.py", r'''
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
''')

add("accounts/models.py", r'''
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return self.username
''')

add("accounts/forms.py", r'''
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'bio', 'avatar')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }
''')

add("accounts/views.py", r'''
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm, SignUpForm


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Welcome to TaskFlow, %s!' % user.username)
        return redirect('dashboard:home')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile(request):
    form = ProfileForm(
        request.POST or None, request.FILES or None, instance=request.user
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your profile has been updated.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})
''')

add("accounts/urls.py", r'''
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='accounts/login.html'),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
]
''')

add("accounts/admin.py", r'''
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields': ('bio', 'avatar')}),
    )
    list_display = ('username', 'email', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'date_joined')
''')

add("accounts/tests.py", r'''
from django.test import TestCase
from django.urls import reverse


class AccountViewTests(TestCase):
    def setUp(self):
        self.register_url = reverse('accounts:register')
        self.login_url = reverse('accounts:login')
        self.profile_url = reverse('accounts:profile')

    def test_register_page_renders(self):
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Create your account')

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(self.register_url, {
            'username': 'ada',
            'email': 'ada@example.com',
            'password1': 'S3curePass!w',
            'password2': 'S3curePass!w',
        })
        self.assertRedirects(response, reverse('dashboard:home'))
        self.assertTrue(self.client.session.get('_auth_user_id'))

    def test_login_page_renders(self):
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Log in')

    def test_profile_requires_login(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, 302)
''')

add("accounts/migrations/__init__.py", '')

# ---------------------------------------------------------------------------
# 4. projects app
# ---------------------------------------------------------------------------

add("projects/__init__.py", '')

add("projects/apps.py", r'''
from django.apps import AppConfig


class ProjectsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'projects'
''')

add("projects/models.py", r'''
from django.conf import settings
from django.db import models


class Project(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_projects',
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='projects',
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('projects:detail', args=[self.pk])

    def is_member(self, user):
        return user.is_authenticated and (
            self.owner_id == user.pk or self.members.filter(pk=user.pk).exists()
        )
''')

add("projects/forms.py", r'''
from django import forms

from accounts.models import User
from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ('name', 'description', 'members')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        if owner is not None:
            self.fields['members'].queryset = User.objects.exclude(pk=owner.pk)
''')

add("projects/views.py", r'''
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from tasks.models import Task
from .forms import ProjectForm
from .models import Project


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'

    def get_queryset(self):
        return Project.objects.filter(members=self.request.user).annotate(
            open_tasks=Count('tasks', filter=~Q(tasks__status='done')),
        )


class ProjectDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Project
    template_name = 'projects/project_detail.html'

    def test_func(self):
        return self.get_object().is_member(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tasks'] = (
            self.object.tasks.select_related('assignee')
            .order_by('status', 'position', 'created_at')
        )
        context['can_delete'] = self.object.owner_id == self.request.user.pk
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['owner'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.members.add(self.request.user)
        messages.success(self.request, 'Project "%s" created.' % self.object.name)
        return response


class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'

    def test_func(self):
        return self.get_object().is_member(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['owner'] = self.get_object().owner
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Project updated.')
        return super().form_valid(form)


class ProjectDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html'
    success_url = '/projects/'

    def test_func(self):
        project = self.get_object()
        return project.owner_id == self.request.user.pk

    def form_valid(self, form):
        messages.success(self.request, 'Project deleted.')
        return super().form_valid(form)
''')

add("projects/urls.py", r'''
from django.urls import path

from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='list'),
    path('new/', views.ProjectCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ProjectDetailView.as_view(), name='detail'),
    path('<int:pk>/update/', views.ProjectUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.ProjectDeleteView.as_view(), name='delete'),
]
''')

add("projects/admin.py", r'''
from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at', 'updated_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    filter_horizontal = ('members',)
''')

add("projects/tests.py", r'''
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from .models import Project


class ProjectViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ada', 'ada@example.com', 'S3curePass!w')
        self.other = User.objects.create_user('bob', 'bob@example.com', 'S3curePass!w')
        self.project = Project.objects.create(name='Alpha', owner=self.user)
        self.project.members.add(self.user)
        self.list_url = reverse('projects:list')

    def test_login_required(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 302)

    def test_member_sees_project(self):
        self.client.login(username='ada', password='S3curePass!w')
        response = self.client.get(self.list_url)
        self.assertContains(response, 'Alpha')

    def test_non_member_cannot_view_detail(self):
        self.client.login(username='bob', password='S3curePass!w')
        response = self.client.get(
            reverse('projects:detail', args=[self.project.pk])
        )
        self.assertEqual(response.status_code, 403)

    def test_creator_becomes_member(self):
        self.client.login(username='ada', password='S3curePass!w')
        response = self.client.post(reverse('projects:create'), {
            'name': 'Beta',
            'description': 'Second project',
        })
        project = Project.objects.get(name='Beta')
        self.assertIn(self.user, project.members.all())
        self.assertRedirects(response, project.get_absolute_url())
''')

add("projects/migrations/__init__.py", '')

# ---------------------------------------------------------------------------
# 5. tasks app
# ---------------------------------------------------------------------------

add("tasks/__init__.py", '')

add("tasks/apps.py", r'''
from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tasks'

    def ready(self):
        from . import signals  # noqa: F401
''')

add("tasks/models.py", r'''
from django.conf import settings
from django.db import models


class Task(models.Model):
    class Status(models.TextChoices):
        TODO = 'todo', 'To do'
        IN_PROGRESS = 'in_progress', 'In progress'
        REVIEW = 'review', 'Review'
        DONE = 'done', 'Done'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        URGENT = 'urgent', 'Urgent'

    project = models.ForeignKey(
        'projects.Project', on_delete=models.CASCADE, related_name='tasks'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='assigned_tasks',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_tasks',
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.TODO
    )
    priority = models.CharField(
        max_length=20, choices=Priority.choices, default=Priority.MEDIUM
    )
    due_date = models.DateField(null=True, blank=True)
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['position', 'created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('tasks:detail', args=[self.pk])


class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments'
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return 'Comment by %s on %s' % (self.author, self.task)


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.message
''')

add("tasks/signals.py", r'''
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Notification, Task


@receiver(post_save, sender=Task)
def notify_assignee(sender, instance, created, **kwargs):
    if created and instance.assignee and instance.assignee_id != instance.created_by_id:
        Notification.objects.create(
            recipient=instance.assignee,
            message='You were assigned "%s" in project %s.' % (
                instance.title, instance.project.name
            ),
            link='/tasks/%d/' % instance.pk,
        )
''')

add("tasks/forms.py", r'''
from django import forms

from accounts.models import User
from projects.models import Project
from .models import Comment, Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            'project', 'title', 'description', 'assignee',
            'status', 'priority', 'due_date',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['project'].queryset = Project.objects.filter(members=user)
            self.fields['assignee'].queryset = User.objects.filter(
                projects__in=Project.objects.filter(members=user)
            ).distinct()

    def clean_assignee(self):
        assignee = self.cleaned_data.get('assignee')
        project = self.cleaned_data.get('project')
        if assignee and project and not project.is_member(assignee):
            raise forms.ValidationError('The assignee must be a project member.')
        return assignee


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('body',)
        widgets = {'body': forms.Textarea(attrs={'rows': 3})}
''')

add("tasks/views.py", r'''
import calendar
from datetime import date

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView, View,
)

from projects.models import Project
from .forms import CommentForm, TaskForm
from .models import Comment, Task


class TaskListView(LoginRequiredMixin, ListView):
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        queryset = Task.objects.filter(
            project__members=self.request.user
        ).select_related('project', 'assignee')
        status = self.request.GET.get('status', '')
        if status in Task.Status.values:
            queryset = queryset.filter(status=status)
        priority = self.request.GET.get('priority', '')
        if priority in Task.Priority.values:
            queryset = queryset.filter(priority=priority)
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(title__icontains=query)
        return queryset


class TaskDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'

    def test_func(self):
        return self.get_object().project.is_member(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment_form'] = CommentForm()
        return context


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def get_initial(self):
        initial = super().get_initial()
        project_pk = self.request.GET.get('project') or self.kwargs.get('project_pk')
        if project_pk:
            project = get_object_or_404(
                Project, pk=project_pk, members=self.request.user
            )
            initial['project'] = project
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Task created.')
        return super().form_valid(form)


class TaskUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'

    def test_func(self):
        return self.get_object().project.is_member(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Task updated.')
        return super().form_valid(form)


class TaskDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'

    def test_func(self):
        return self.get_object().project.is_member(self.request.user)

    def get_success_url(self):
        return reverse('projects:detail', args=[self.object.project_id])

    def form_valid(self, form):
        messages.success(self.request, 'Task deleted.')
        return super().form_valid(form)


class CommentCreateView(LoginRequiredMixin, View):
    def post(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        if not task.project.is_member(request.user):
            messages.error(request, 'You are not a member of this project.')
            return redirect('dashboard:home')
        form = CommentForm(request.POST)
        if form.is_valid():
            Comment.objects.create(
                task=task, author=request.user, body=form.cleaned_data['body']
            )
            messages.success(request, 'Comment added.')
        return redirect('tasks:detail', pk=task.pk)


class KanbanView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'tasks/task_kanban.html'

    def test_func(self):
        project = get_object_or_404(Project, pk=self.kwargs['project_pk'])
        return project.is_member(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = get_object_or_404(Project, pk=self.kwargs['project_pk'])
        tasks = project.tasks.select_related('assignee')
        context['project'] = project
        context['columns'] = [
            {
                'status': value,
                'label': label,
                'tasks': [t for t in tasks if t.status == value],
            }
            for value, label in Task.Status.choices
        ]
        return context


class CalendarView(LoginRequiredMixin, TemplateView):
    template_name = 'tasks/task_calendar.html'

    def get(self, request, *args, **kwargs):
        today = date.today()
        try:
            year = int(request.GET.get('year', today.year))
            month = int(request.GET.get('month', today.month))
            date(year, month, 1)
        except (TypeError, ValueError):
            year, month = today.year, today.month

        month_tasks = Task.objects.filter(
            project__members=request.user,
            due_date__year=year,
            due_date__month=month,
        ).select_related('project')
        tasks_by_day = {}
        for task in month_tasks:
            tasks_by_day.setdefault(task.due_date.day, []).append(task)

        weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(year, month)
        calendar_weeks = [
            [
                {
                    'date': day,
                    'in_month': day.month == month,
                    'is_today': day == today,
                    'tasks': tasks_by_day.get(day.day, []) if day.month == month else [],
                }
                for day in week
            ]
            for week in weeks
        ]

        if month == 1:
            prev_year, prev_month = year - 1, 12
        else:
            prev_year, prev_month = year, month - 1
        if month == 12:
            next_year, next_month = year + 1, 1
        else:
            next_year, next_month = year, month + 1

        context = {
            'year': year,
            'month': month,
            'month_label': date(year, month, 1).strftime('%B %Y'),
            'calendar_weeks': calendar_weeks,
            'prev_url': '?year=%d&month=%d' % (prev_year, prev_month),
            'next_url': '?year=%d&month=%d' % (next_year, next_month),
        }
        return self.render_to_response(context)
''')

add("tasks/urls.py", r'''
from django.urls import path

from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.TaskListView.as_view(), name='list'),
    path('kanban/<int:project_pk>/', views.KanbanView.as_view(), name='kanban'),
    path('calendar/', views.CalendarView.as_view(), name='calendar'),
    path('project/<int:project_pk>/new/', views.TaskCreateView.as_view(), name='create'),
    path('<int:pk>/', views.TaskDetailView.as_view(), name='detail'),
    path('<int:pk>/update/', views.TaskUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.TaskDeleteView.as_view(), name='delete'),
    path('<int:pk>/comment/', views.CommentCreateView.as_view(), name='comment'),
]
''')

add("tasks/admin.py", r'''
from django.contrib import admin

from .models import Comment, Notification, Task


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'status', 'priority', 'assignee', 'due_date')
    list_filter = ('status', 'priority', 'project')
    search_fields = ('title', 'description')
    date_hierarchy = 'due_date'
    inlines = [CommentInline]


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'message', 'is_read', 'created_at')
    list_filter = ('is_read',)
''')

add("tasks/tests.py", r'''
import json

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from projects.models import Project
from .models import Notification, Task


class TaskFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ada', 'ada@example.com', 'S3curePass!w')
        self.other = User.objects.create_user('bob', 'bob@example.com', 'S3curePass!w')
        self.project = Project.objects.create(name='Alpha', owner=self.user)
        self.project.members.add(self.user)
        self.client.login(username='ada', password='S3curePass!w')

    def test_task_creation(self):
        response = self.client.post(
            reverse('tasks:create', args=[self.project.pk]),
            {
                'project': self.project.pk,
                'title': 'Write spec',
                'description': '',
                'status': 'todo',
                'priority': 'high',
            },
        )
        task = Task.objects.get(title='Write spec')
        self.assertEqual(task.created_by, self.user)
        self.assertRedirects(response, task.get_absolute_url())

    def test_kanban_view(self):
        Task.objects.create(project=self.project, title='Card')
        response = self.client.get(
            reverse('tasks:kanban', args=[self.project.pk])
        )
        self.assertContains(response, 'Card')

    def test_notification_created_on_assignment(self):
        self.project.members.add(self.other)
        self.client.post(
            reverse('tasks:create', args=[self.project.pk]),
            {
                'project': self.project.pk,
                'title': 'Assign me',
                'assignee': self.other.pk,
                'status': 'todo',
                'priority': 'low',
            },
        )
        self.assertEqual(self.other.notifications.count(), 1)

    def test_api_status_update(self):
        task = Task.objects.create(project=self.project, title='Card')
        response = self.client.patch(
            reverse('api:task-detail', args=[task.pk]),
            data=json.dumps({'status': 'done'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.status, 'done')

    def test_api_non_member_blocked(self):
        project_b = Project.objects.create(name='BobOnly', owner=self.other)
        project_b.members.add(self.other)
        task = Task.objects.create(project=project_b, title='Secret')
        response = self.client.get(
            reverse('api:task-detail', args=[task.pk])
        )
        self.assertEqual(response.status_code, 404)
''')

add("tasks/migrations/__init__.py", '')

# ---------------------------------------------------------------------------
# 6. dashboard app
# ---------------------------------------------------------------------------

add("dashboard/__init__.py", '')

add("dashboard/apps.py", r'''
from django.apps import AppConfig


class DashboardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dashboard'
''')

add("dashboard/views.py", r'''
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from projects.models import Project
from tasks.models import Notification, Task


@login_required
def home(request):
    today = date.today()
    user_projects = Project.objects.filter(members=request.user).annotate(
        open_tasks=Count('tasks', filter=~Q(tasks__status='done')),
    )
    my_tasks = Task.objects.filter(
        project__members=request.user
    ).select_related('project', 'assignee')

    status_counts = {value: 0 for value, _ in Task.Status.choices}
    for value, _ in Task.Status.choices:
        status_counts[value] = my_tasks.filter(status=value).count()
    total_tasks = my_tasks.count()
    done_count = status_counts['done']
    done_percent = round(done_count / total_tasks * 100) if total_tasks else 0

    upcoming = (
        my_tasks.filter(due_date__isnull=False, due_date__gte=today)
        .exclude(status='done')
        .order_by('due_date')[:6]
    )
    overdue = (
        my_tasks.filter(due_date__lt=today)
        .exclude(status='done')
        .order_by('due_date')[:6]
    )
    notifications = Notification.objects.filter(recipient=request.user)[:6]

    return render(request, 'dashboard/dashboard.html', {
        'projects': user_projects,
        'status_counts': status_counts,
        'total_tasks': total_tasks,
        'done_percent': done_percent,
        'upcoming': upcoming,
        'overdue': overdue,
        'notifications': notifications,
    })


@login_required
def notifications(request):
    items = Notification.objects.filter(recipient=request.user)
    if request.method == 'POST':
        if 'mark_all' in request.POST:
            items.update(is_read=True)
            messages.success(request, 'All notifications marked as read.')
        elif 'notification_id' in request.POST:
            Notification.objects.filter(
                pk=request.POST['notification_id'], recipient=request.user
            ).update(is_read=True)
        return redirect('dashboard:notifications')
    return render(request, 'notifications/notification_list.html', {
        'notifications': items,
    })
''')

add("dashboard/urls.py", r'''
from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.home, name='home'),
    path('notifications/', views.notifications, name='notifications'),
]
''')

# ---------------------------------------------------------------------------
# 7. api package
# ---------------------------------------------------------------------------

add("api/__init__.py", '')

add("api/apps.py", r'''
from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
''')

add("api/permissions.py", r'''
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsProjectMember(BasePermission):
    message = 'You must be a member of this project to perform this action.'

    def has_object_permission(self, request, view, obj):
        project = obj if hasattr(obj, 'members') else getattr(obj, 'project', None)
        if project is None:
            return True
        return project.is_member(request.user)
''')

add("api/serializers.py", r'''
from rest_framework import serializers

from accounts.models import User
from projects.models import Project
from tasks.models import Comment, Notification, Task


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email')


class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    members = UserSerializer(many=True, read_only=True)
    task_counts = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            'id', 'name', 'description', 'owner', 'members',
            'created_at', 'updated_at', 'task_counts',
        )
        read_only_fields = ('created_at', 'updated_at')

    def get_task_counts(self, obj):
        counts = {}
        for value, _ in Task.Status.choices:
            counts[value] = obj.tasks.filter(status=value).count()
        return counts


class TaskSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(), required=False, allow_null=True
    )
    project_name = serializers.CharField(source='project.name', read_only=True)
    assignee = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), required=False, allow_null=True
    )
    assignee_username = serializers.CharField(
        source='assignee.username', read_only=True
    )

    class Meta:
        model = Task
        fields = (
            'id', 'project', 'project_name', 'title', 'description',
            'assignee', 'assignee_username', 'created_by', 'status',
            'priority', 'due_date', 'position', 'created_at', 'updated_at',
        )
        read_only_fields = ('created_by', 'position', 'created_at', 'updated_at')

    def validate_project(self, value):
        if value is not None and not value.is_member(self.context['request'].user):
            raise serializers.ValidationError(
                'You must be a member of this project.'
            )
        return value

    def validate(self, attrs):
        if self.instance is None and not attrs.get('project'):
            raise serializers.ValidationError(
                {'project': 'This field is required.'}
            )
        return attrs


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'task', 'author', 'body', 'created_at')
        read_only_fields = ('author', 'created_at')

    def validate_task(self, value):
        if not value.project.is_member(self.context['request'].user):
            raise serializers.ValidationError(
                'You must be a member of this project.'
            )
        return value


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'message', 'link', 'is_read', 'created_at')
        read_only_fields = ('message', 'link', 'created_at')
''')

add("api/views.py", r'''
from django.db.models import Q
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from projects.models import Project
from tasks.models import Comment, Notification, Task

from .permissions import IsProjectMember
from .serializers import (
    CommentSerializer, NotificationSerializer, ProjectSerializer, TaskSerializer,
)


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsProjectMember]
    search_fields = ('name', 'description')
    ordering_fields = ('name', 'created_at', 'updated_at')

    def get_queryset(self):
        return Project.objects.filter(members=self.request.user).distinct()

    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        project.members.add(self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsProjectMember]
    filterset_fields = ('project', 'status', 'priority', 'assignee')
    search_fields = ('title', 'description')
    ordering_fields = ('due_date', 'priority', 'status', 'created_at')

    def get_queryset(self):
        return Task.objects.filter(
            project__members=self.request.user
        ).select_related('project', 'assignee').distinct()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsProjectMember]
    filterset_fields = ('task',)

    def get_queryset(self):
        return Comment.objects.filter(
            Q(task__project__members=self.request.user) | Q(author=self.request.user)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class NotificationViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    serializer_class = NotificationSerializer
    filterset_fields = ('is_read',)

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'marked as read'})

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'status': 'all marked as read'})
''')

add("api/urls.py", r'''
from rest_framework.routers import DefaultRouter
from django.urls import include, path

from . import views

app_name = 'api'

router = DefaultRouter()
router.register('projects', views.ProjectViewSet, basename='project')
router.register('tasks', views.TaskViewSet, basename='task')
router.register('comments', views.CommentViewSet, basename='comment')
router.register('notifications', views.NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]
''')

# ---------------------------------------------------------------------------
# 8. Templates
# ---------------------------------------------------------------------------

add("templates/base.html", r'''
{% load static %}
<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}TaskFlow{% endblock %}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
    <link rel="stylesheet" href="{% static 'css/responsive.css' %}">
    {% block extra_css %}{% endblock %}
</head>
<body>
    <header class="topbar">
        <div class="topbar-inner">
            <a href="{% url 'dashboard:home' %}" class="brand">
                <span class="brand-mark">TF</span>
                <span class="brand-name">TaskFlow</span>
            </a>
            {% if user.is_authenticated %}
            <nav class="main-nav" id="main-nav">
                <a href="{% url 'dashboard:home' %}">Dashboard</a>
                <a href="{% url 'projects:list' %}">Projects</a>
                <a href="{% url 'tasks:list' %}">Tasks</a>
                <a href="{% url 'tasks:calendar' %}">Calendar</a>
            </nav>
            <div class="topbar-actions">
                <a href="{% url 'dashboard:notifications' %}" class="icon-btn" aria-label="Notifications">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>
                    {% if unread_notifications %}
                    <span class="badge-dot">{{ unread_notifications }}</span>
                    {% endif %}
                </a>
                <button id="theme-toggle" class="icon-btn" type="button" aria-label="Toggle theme">
                    <svg class="icon-sun" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>
                    <svg class="icon-moon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
                </button>
                <div class="dropdown" data-dropdown>
                    <button class="user-chip" type="button" data-dropdown-toggle>
                        <span class="avatar-initials">{{ user.username|first|upper }}</span>
                        <span class="user-name">{{ user.username }}</span>
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
                    </button>
                    <div class="dropdown-menu" hidden>
                        <a href="{% url 'accounts:profile' %}">My profile</a>
                        <form method="post" action="{% url 'accounts:logout' %}">
                            {% csrf_token %}
                            <button type="submit" class="link-danger">Log out</button>
                        </form>
                    </div>
                </div>
            </div>
            {% else %}
            <div class="topbar-actions">
                <a class="btn btn-ghost" href="{% url 'accounts:login' %}">Log in</a>
                <a class="btn btn-primary" href="{% url 'accounts:register' %}">Sign up</a>
            </div>
            {% endif %}
        </div>
    </header>

    {% if messages %}
    <div class="messages container">
        {% for message in messages %}
        <div class="alert alert-{{ message.tags }}">{{ message }}<button type="button" class="alert-close" data-dismiss>&times;</button></div>
        {% endfor %}
    </div>
    {% endif %}

    <main class="main">
        <div class="container">
            {% block content %}{% endblock %}
        </div>
    </main>

    <footer class="footer">
        <div class="container">TaskFlow &middot; Plan together, ship faster.</div>
    </footer>

    <script src="{% static 'js/theme.js' %}"></script>
    <script src="{% static 'js/main.js' %}"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
''')

add("templates/accounts/login.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Log in - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/auth.css' %}">{% endblock %}
{% block content %}
<div class="auth-wrap">
    <div class="auth-card">
        <h1>Welcome back</h1>
        <p class="auth-subtitle">Log in to continue to TaskFlow.</p>
        <form method="post">
            {% csrf_token %}
            {{ form.non_field_errors }}
            {% for field in form %}
            <div class="form-group">
                <label for="{{ field.id_for_label }}">{{ field.label }}</label>
                {{ field }}
                {{ field.errors }}
            </div>
            {% endfor %}
            <button type="submit" class="btn btn-primary btn-block">Log in</button>
        </form>
        <p class="auth-alt">No account yet? <a href="{% url 'accounts:register' %}">Create one</a></p>
    </div>
</div>
{% endblock %}
''')

add("templates/accounts/register.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Sign up - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/auth.css' %}">{% endblock %}
{% block content %}
<div class="auth-wrap">
    <div class="auth-card">
        <h1>Create your account</h1>
        <p class="auth-subtitle">Start organizing projects and tasks in minutes.</p>
        <form method="post">
            {% csrf_token %}
            {{ form.non_field_errors }}
            {% for field in form %}
            <div class="form-group">
                <label for="{{ field.id_for_label }}">{{ field.label }}</label>
                {{ field }}
                {{ field.errors }}
            </div>
            {% endfor %}
            <button type="submit" class="btn btn-primary btn-block">Sign up</button>
        </form>
        <p class="auth-alt">Already registered? <a href="{% url 'accounts:login' %}">Log in</a></p>
    </div>
</div>
{% endblock %}
''')

add("templates/accounts/profile.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}My profile - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/auth.css' %}">{% endblock %}
{% block content %}
<div class="auth-wrap">
    <div class="auth-card">
        <h1>My profile</h1>
        <p class="auth-subtitle">Signed in as <strong>{{ user.username }}</strong></p>
        <form method="post" enctype="multipart/form-data">
            {% csrf_token %}
            {% for field in form %}
            <div class="form-group">
                <label for="{{ field.id_for_label }}">{{ field.label }}</label>
                {{ field }}
                {{ field.errors }}
            </div>
            {% endfor %}
            <button type="submit" class="btn btn-primary btn-block">Save changes</button>
        </form>
    </div>
</div>
{% endblock %}
''')

add("templates/dashboard/dashboard.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Dashboard - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/dashboard.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>Dashboard</h1>
        <p class="page-sub">Hello {{ user.username }}, here is your work at a glance.</p>
    </div>
    <a class="btn btn-primary" href="{% url 'projects:create' %}">New project</a>
</div>

<section class="stat-grid" data-animate-stats>
    <div class="stat-card">
        <span class="stat-label">Projects</span>
        <span class="stat-value">{{ projects|length }}</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Total tasks</span>
        <span class="stat-value">{{ total_tasks }}</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">To do</span>
        <span class="stat-value">{{ status_counts.todo }}</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">In progress</span>
        <span class="stat-value">{{ status_counts.in_progress }}</span>
    </div>
    <div class="stat-card">
        <span class="stat-label">Completed</span>
        <span class="stat-value">{{ status_counts.done }}</span>
    </div>
</section>

<section class="panel">
    <h2 class="panel-title">Completion</h2>
    <div class="progress-track"><div class="progress-fill" data-progress="{{ done_percent }}"></div></div>
    <p class="progress-caption">{{ done_percent }}% of your tasks are done.</p>
</section>

<div class="panel-grid">
    <section class="panel">
        <h2 class="panel-title">Upcoming deadlines</h2>
        {% if upcoming %}
        <ul class="item-list">
            {% for task in upcoming %}
            <li>
                <a href="{% url 'tasks:detail' task.pk %}">
                    <span>{{ task.title }}</span>
                    <span class="muted">{{ task.due_date }} &middot; {{ task.project.name }}</span>
                </a>
            </li>
            {% endfor %}
        </ul>
        {% else %}<p class="muted">Nothing due in the next days. Enjoy!</p>{% endif %}
    </section>

    <section class="panel">
        <h2 class="panel-title">Overdue</h2>
        {% if overdue %}
        <ul class="item-list">
            {% for task in overdue %}
            <li>
                <a href="{% url 'tasks:detail' task.pk %}">
                    <span class="text-danger">{{ task.title }}</span>
                    <span class="muted">was due {{ task.due_date }}</span>
                </a>
            </li>
            {% endfor %}
        </ul>
        {% else %}<p class="muted">No overdue tasks.</p>{% endif %}
    </section>
</div>

<div class="panel-grid">
    <section class="panel">
        <h2 class="panel-title">Your projects</h2>
        {% if projects %}
        <ul class="item-list">
            {% for project in projects %}
            <li>
                <a href="{% url 'projects:detail' project.pk %}">
                    <span>{{ project.name }}</span>
                    <span class="muted">{{ project.open_tasks }} open tasks</span>
                </a>
            </li>
            {% endfor %}
        </ul>
        {% else %}<p class="muted">No projects yet.</p>{% endif %}
    </section>

    <section class="panel">
        <h2 class="panel-title">Recent notifications</h2>
        {% if notifications %}
        <ul class="item-list">
            {% for notification in notifications %}
            <li>
                <a href="{% url 'dashboard:notifications' %}">
                    <span>{{ notification.message }}</span>
                </a>
            </li>
            {% endfor %}
        </ul>
        {% else %}<p class="muted">No notifications.</p>{% endif %}
    </section>
</div>
{% endblock %}
{% block extra_js %}<script src="{% static 'js/dashboard.js' %}"></script>{% endblock %}
''')

add("templates/projects/project_list.html", r'''
{% extends 'base.html' %}
{% block title %}Projects - TaskFlow{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>Projects</h1>
        <p class="page-sub">All projects you are a member of.</p>
    </div>
    <a class="btn btn-primary" href="{% url 'projects:create' %}">New project</a>
</div>

{% if projects %}
<div class="card-grid">
    {% for project in projects %}
    <a class="card project-card" href="{% url 'projects:detail' project.pk %}">
        <h3>{{ project.name }}</h3>
        <p class="muted">{{ project.description|truncatechars:120 }}</p>
        <div class="card-foot">
            <span class="badge badge-neutral">{{ project.open_tasks }} open</span>
            <span class="muted small">Updated {{ project.updated_at|date:'M d, Y' }}</span>
        </div>
    </a>
    {% endfor %}
</div>
{% else %}
<div class="empty-state">
    <h2>No projects yet</h2>
    <p class="muted">Create your first project to start adding tasks.</p>
    <a class="btn btn-primary" href="{% url 'projects:create' %}">Create project</a>
</div>
{% endif %}
{% endblock %}
''')

add("templates/projects/project_detail.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}{{ project.name }} - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/tasks.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>{{ project.name }}</h1>
        <p class="page-sub">Owner: {{ project.owner.username }}</p>
    </div>
    <div class="btn-row">
        <a class="btn btn-secondary" href="{% url 'tasks:kanban' project.pk %}">Kanban board</a>
        <a class="btn btn-secondary" href="{% url 'projects:update' project.pk %}">Edit</a>
        {% if can_delete %}
        <a class="btn btn-danger-ghost" href="{% url 'projects:delete' project.pk %}">Delete</a>
        {% endif %}
    </div>
</div>

{% if project.description %}<section class="panel"><p>{{ project.description }}</p></section>{% endif %}

<section class="panel">
    <div class="panel-head">
        <h2 class="panel-title">Tasks</h2>
        <a class="btn btn-primary" href="{% url 'tasks:create' project.pk %}">New task</a>
    </div>
    {% if tasks %}
    <table class="table">
        <thead>
            <tr><th>Title</th><th>Status</th><th>Priority</th><th>Assignee</th><th>Due</th></tr>
        </thead>
        <tbody>
            {% for task in tasks %}
            <tr>
                <td><a href="{% url 'tasks:detail' task.pk %}">{{ task.title }}</a></td>
                <td><span class="badge badge-{{ task.status }}">{{ task.get_status_display }}</span></td>
                <td><span class="badge badge-priority-{{ task.priority }}">{{ task.get_priority_display }}</span></td>
                <td>{{ task.assignee.username|default:'-' }}</td>
                <td>{{ task.due_date|default:'-' }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <p class="muted">No tasks in this project yet.</p>
    {% endif %}
</section>

<section class="panel">
    <h2 class="panel-title">Members</h2>
    <p class="muted">{% for member in project.members.all %}{{ member.username }}{% if not forloop.last %}, {% endif %}{% endfor %}</p>
</section>
{% endblock %}
''')

add("templates/projects/project_form.html", r'''
{% extends 'base.html' %}
{% block title %}{% if object %}Edit project{% else %}New project{% endif %} - TaskFlow{% endblock %}
{% block content %}
<div class="form-page">
    <h1>{% if object %}Edit "{{ object.name }}"{% else %}New project{% endif %}</h1>
    <form method="post">
        {% csrf_token %}
        {{ form.non_field_errors }}
        {% for field in form %}
        <div class="form-group">
            <label for="{{ field.id_for_label }}">{{ field.label }}</label>
            {{ field }}
            {{ field.errors }}
        </div>
        {% endfor %}
        <div class="btn-row">
            <button type="submit" class="btn btn-primary">Save</button>
            <a class="btn btn-ghost" href="{% if object %}{% url 'projects:detail' object.pk %}{% else %}{% url 'projects:list' %}{% endif %}">Cancel</a>
        </div>
    </form>
</div>
{% endblock %}
''')

add("templates/projects/project_confirm_delete.html", r'''
{% extends 'base.html' %}
{% block title %}Delete project - TaskFlow{% endblock %}
{% block content %}
<div class="form-page">
    <h1>Delete "{{ project.name }}"?</h1>
    <p>This will permanently remove the project and all of its tasks and comments. This action cannot be undone.</p>
    <form method="post">
        {% csrf_token %}
        <div class="btn-row">
            <button type="submit" class="btn btn-danger">Yes, delete project</button>
            <a class="btn btn-ghost" href="{% url 'projects:detail' project.pk %}">Cancel</a>
        </div>
    </form>
</div>
{% endblock %}
''')

add("templates/tasks/task_list.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Tasks - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/tasks.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>Tasks</h1>
        <p class="page-sub">All tasks across your projects.</p>
    </div>
    <a class="btn btn-primary" href="{% url 'tasks:calendar' %}">Calendar view</a>
</div>

<form method="get" class="filter-bar" data-auto-submit>
    <input type="search" name="q" value="{{ request.GET.q|default:'' }}" placeholder="Search tasks...">
    <select name="status">
        <option value="">All statuses</option>
        <option value="todo" {% if request.GET.status == 'todo' %}selected{% endif %}>To do</option>
        <option value="in_progress" {% if request.GET.status == 'in_progress' %}selected{% endif %}>In progress</option>
        <option value="review" {% if request.GET.status == 'review' %}selected{% endif %}>Review</option>
        <option value="done" {% if request.GET.status == 'done' %}selected{% endif %}>Done</option>
    </select>
    <select name="priority">
        <option value="">All priorities</option>
        <option value="low" {% if request.GET.priority == 'low' %}selected{% endif %}>Low</option>
        <option value="medium" {% if request.GET.priority == 'medium' %}selected{% endif %}>Medium</option>
        <option value="high" {% if request.GET.priority == 'high' %}selected{% endif %}>High</option>
        <option value="urgent" {% if request.GET.priority == 'urgent' %}selected{% endif %}>Urgent</option>
    </select>
    <button type="submit" class="btn btn-secondary">Filter</button>
</form>

{% if tasks %}
<table class="table">
    <thead>
        <tr><th>Title</th><th>Project</th><th>Status</th><th>Priority</th><th>Assignee</th><th>Due</th></tr>
    </thead>
    <tbody>
        {% for task in tasks %}
        <tr>
            <td><a href="{% url 'tasks:detail' task.pk %}">{{ task.title }}</a></td>
            <td>{{ task.project.name }}</td>
            <td><span class="badge badge-{{ task.status }}">{{ task.get_status_display }}</span></td>
            <td><span class="badge badge-priority-{{ task.priority }}">{{ task.get_priority_display }}</span></td>
            <td>{{ task.assignee.username|default:'-' }}</td>
            <td>{{ task.due_date|default:'-' }}</td>
        </tr>
        {% endfor %}
    </tbody>
</table>
{% else %}
<div class="empty-state">
    <h2>No tasks found</h2>
    <p class="muted">Adjust the filters or create a task from a project page.</p>
</div>
{% endif %}
{% endblock %}
{% block extra_js %}<script src="{% static 'js/tasks.js' %}"></script>{% endblock %}
''')

add("templates/tasks/task_detail.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}{{ task.title }} - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/tasks.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>{{ task.title }}</h1>
        <p class="page-sub">In <a href="{% url 'projects:detail' task.project_id %}">{{ task.project.name }}</a></p>
    </div>
    <div class="btn-row">
        <a class="btn btn-secondary" href="{% url 'tasks:update' task.pk %}">Edit</a>
        <a class="btn btn-danger-ghost" href="{% url 'tasks:delete' task.pk %}">Delete</a>
    </div>
</div>

<div class="task-layout">
    <section class="panel">
        {% if task.description %}<p>{{ task.description|linebreaksbr }}</p>{% else %}<p class="muted">No description.</p>{% endif %}
    </section>

    <aside class="panel task-meta">
        <h2 class="panel-title">Details</h2>
        <dl class="meta-list">
            <div><dt>Status</dt><dd><span class="badge badge-{{ task.status }}">{{ task.get_status_display }}</span></dd></div>
            <div><dt>Priority</dt><dd><span class="badge badge-priority-{{ task.priority }}">{{ task.get_priority_display }}</span></dd></div>
            <div><dt>Assignee</dt><dd>{{ task.assignee.username|default:'Unassigned' }}</dd></div>
            <div><dt>Created by</dt><dd>{{ task.created_by.username|default:'-' }}</dd></div>
            <div><dt>Due date</dt><dd>{{ task.due_date|default:'-' }}</dd></div>
            <div><dt>Updated</dt><dd>{{ task.updated_at|date:'M d, Y H:i' }}</dd></div>
        </dl>
    </aside>
</div>

<section class="panel">
    <h2 class="panel-title">Comments</h2>
    {% if task.comments.all %}
    <ul class="comment-list">
        {% for comment in task.comments.all %}
        <li class="comment">
            <div class="comment-head">
                <strong>{{ comment.author.username }}</strong>
                <span class="muted small">{{ comment.created_at|date:'M d, Y H:i' }}</span>
            </div>
            <p>{{ comment.body|linebreaksbr }}</p>
        </li>
        {% endfor %}
    </ul>
    {% else %}
    <p class="muted">No comments yet.</p>
    {% endif %}

    <form method="post" action="{% url 'tasks:comment' task.pk %}" class="comment-form">
        {% csrf_token %}
        {{ comment_form.body }}
        <button type="submit" class="btn btn-primary">Add comment</button>
    </form>
</section>
{% endblock %}
''')

add("templates/tasks/task_form.html", r'''
{% extends 'base.html' %}
{% block title %}{% if object %}Edit task{% else %}New task{% endif %} - TaskFlow{% endblock %}
{% block content %}
<div class="form-page">
    <h1>{% if object %}Edit "{{ object.title }}"{% else %}New task{% endif %}</h1>
    <form method="post">
        {% csrf_token %}
        {{ form.non_field_errors }}
        {% for field in form %}
        <div class="form-group">
            <label for="{{ field.id_for_label }}">{{ field.label }}</label>
            {{ field }}
            {{ field.errors }}
        </div>
        {% endfor %}
        <div class="btn-row">
            <button type="submit" class="btn btn-primary">Save</button>
            <a class="btn btn-ghost" href="{% if object %}{% url 'tasks:detail' object.pk %}{% else %}{% url 'tasks:list' %}{% endif %}">Cancel</a>
        </div>
    </form>
</div>
{% endblock %}
''')

add("templates/tasks/task_confirm_delete.html", r'''
{% extends 'base.html' %}
{% block title %}Delete task - TaskFlow{% endblock %}
{% block content %}
<div class="form-page">
    <h1>Delete "{{ task.title }}"?</h1>
    <p>This will permanently remove the task and its comments. This action cannot be undone.</p>
    <form method="post">
        {% csrf_token %}
        <div class="btn-row">
            <button type="submit" class="btn btn-danger">Yes, delete task</button>
            <a class="btn btn-ghost" href="{% url 'tasks:detail' task.pk %}">Cancel</a>
        </div>
    </form>
</div>
{% endblock %}
''')

add("templates/tasks/task_kanban.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Kanban - {{ project.name }} - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/tasks.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>{{ project.name }} board</h1>
        <p class="page-sub">Drag cards between columns to update their status.</p>
    </div>
    <div class="btn-row">
        <a class="btn btn-secondary" href="{% url 'projects:detail' project.pk %}">Project</a>
        <a class="btn btn-primary" href="{% url 'tasks:create' project.pk %}">New task</a>
    </div>
</div>

<form class="hidden-csrf" hidden>{% csrf_token %}</form>

<div class="kanban" data-kanban data-project-id="{{ project.pk }}">
    {% for column in columns %}
    <div class="kanban-column" data-status="{{ column.status }}">
        <header class="kanban-column-head">
            <h2>{{ column.label }}</h2>
            <span class="badge badge-neutral">{{ column.tasks|length }}</span>
        </header>
        <div class="kanban-column-body">
            {% for task in column.tasks %}
            <a class="task-card" draggable="true" data-task-id="{{ task.pk }}"
               href="{% url 'tasks:detail' task.pk %}">
                <span class="task-card-title">{{ task.title }}</span>
                <span class="task-card-meta">
                    <span class="badge badge-priority-{{ task.priority }}">{{ task.get_priority_display }}</span>
                    {% if task.due_date %}<span class="muted small">{{ task.due_date }}</span>{% endif %}
                    {% if task.assignee %}<span class="avatar-initials small">{{ task.assignee.username|first|upper }}</span>{% endif %}
                </span>
            </a>
            {% endfor %}
        </div>
    </div>
    {% endfor %}
</div>
{% endblock %}
{% block extra_js %}<script src="{% static 'js/kanban.js' %}"></script>{% endblock %}
''')

add("templates/tasks/task_calendar.html", r'''
{% extends 'base.html' %}
{% load static %}
{% block title %}Calendar - TaskFlow{% endblock %}
{% block extra_css %}<link rel="stylesheet" href="{% static 'css/tasks.css' %}">{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>{{ month_label }}</h1>
        <p class="page-sub">Tasks with a due date this month.</p>
    </div>
    <div class="btn-row">
        <a class="btn btn-secondary" href="{{ prev_url }}">&larr; Previous</a>
        <a class="btn btn-secondary" href="{{ next_url }}">Next &rarr;</a>
    </div>
</div>

<section class="panel">
    <div class="calendar">
        <div class="calendar-head">
            <div>Mon</div><div>Tue</div><div>Wed</div><div>Thu</div>
            <div>Fri</div><div>Sat</div><div>Sun</div>
        </div>
        {% for week in calendar_weeks %}
        <div class="calendar-row">
            {% for cell in week %}
            <div class="calendar-cell{% if not cell.in_month %} is-outside{% endif %}{% if cell.is_today %} is-today{% endif %}">
                <span class="calendar-day">{{ cell.date.day }}</span>
                {% for task in cell.tasks %}
                <a class="calendar-task priority-{{ task.priority }}" href="{% url 'tasks:detail' task.pk %}">{{ task.title|truncatechars:18 }}</a>
                {% endfor %}
            </div>
            {% endfor %}
        </div>
        {% endfor %}
    </div>
</section>
{% endblock %}
''')

add("templates/notifications/notification_list.html", r'''
{% extends 'base.html' %}
{% block title %}Notifications - TaskFlow{% endblock %}
{% block content %}
<div class="page-head">
    <div>
        <h1>Notifications</h1>
        <p class="page-sub">Everything that happened in your projects.</p>
    </div>
    <form method="post">
        {% csrf_token %}
        <button type="submit" name="mark_all" value="1" class="btn btn-secondary">Mark all as read</button>
    </form>
</div>

{% if notifications %}
<ul class="item-list panel">
    {% for notification in notifications %}
    <li class="notification-item{% if not notification.is_read %} is-unread{% endif %}">
        <a href="{{ notification.link|default:'#' }}">{{ notification.message }}</a>
        <span class="muted small">{{ notification.created_at|date:'M d, Y H:i' }}</span>
        {% if not notification.is_read %}
        <form method="post">
            {% csrf_token %}
            <button type="submit" name="notification_id" value="{{ notification.pk }}" class="link-btn">Mark read</button>
        </form>
        {% endif %}
    </li>
    {% endfor %}
</ul>
{% else %}
<div class="empty-state">
    <h2>All caught up</h2>
    <p class="muted">You have no notifications yet.</p>
</div>
{% endif %}
{% endblock %}
''')

add("templates/errors/403.html", r'''
{% extends 'base.html' %}
{% block title %}Forbidden - TaskFlow{% endblock %}
{% block content %}
<div class="error-page">
    <h1>403</h1>
    <p>You do not have permission to view this page.</p>
    <a class="btn btn-primary" href="/">Back to home</a>
</div>
{% endblock %}
''')

add("templates/errors/404.html", r'''
{% extends 'base.html' %}
{% block title %}Not found - TaskFlow{% endblock %}
{% block content %}
<div class="error-page">
    <h1>404</h1>
    <p>The page you are looking for does not exist.</p>
    <a class="btn btn-primary" href="/">Back to home</a>
</div>
{% endblock %}
''')

add("templates/errors/500.html", r'''
{% extends 'base.html' %}
{% block title %}Server error - TaskFlow{% endblock %}
{% block content %}
<div class="error-page">
    <h1>500</h1>
    <p>Something went wrong on our side. Please try again.</p>
    <a class="btn btn-primary" href="/">Back to home</a>
</div>
{% endblock %}
''')

# ---------------------------------------------------------------------------
# 9. Static assets - CSS
# ---------------------------------------------------------------------------

add("static/css/style.css", r'''
:root {
    --primary-50: #effcf8;
    --primary-100: #d6f5ea;
    --primary-300: #5fd3b0;
    --primary-500: #14a37f;
    --primary-600: #0f8268;
    --primary-700: #0b6552;
    --neutral-50: #f8fafb;
    --neutral-100: #eef2f4;
    --neutral-200: #dfe6ea;
    --neutral-400: #94a3ad;
    --neutral-600: #55666f;
    --neutral-800: #273238;
    --neutral-900: #14191d;
    --success: #1d9a6c;
    --warning: #d97706;
    --danger: #dc2626;
    --radius-sm: 6px;
    --radius-md: 10px;
    --radius-lg: 16px;
    --shadow-sm: 0 1px 2px rgba(20, 25, 29, 0.06);
    --shadow-md: 0 4px 14px rgba(20, 25, 29, 0.08);
    --bg: var(--neutral-50);
    --surface: #ffffff;
    --text: var(--neutral-900);
    --text-muted: var(--neutral-600);
    --border: var(--neutral-200);
    --header-bg: rgba(255, 255, 255, 0.92);
    --font: 'Inter', -apple-system, 'Segoe UI', sans-serif;
}

[data-theme='dark'] {
    --bg: #10161a;
    --surface: #1a2228;
    --text: #e8edf0;
    --text-muted: #9db0ba;
    --border: #2b3740;
    --header-bg: rgba(16, 22, 26, 0.92);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.4);
    --shadow-md: 0 4px 14px rgba(0, 0, 0, 0.45);
}

* { box-sizing: border-box; margin: 0; padding: 0; }

html { scroll-behavior: smooth; }

body {
    font-family: var(--font);
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

h1 { font-size: 1.75rem; font-weight: 700; line-height: 1.2; }
h2 { font-size: 1.25rem; font-weight: 600; line-height: 1.2; }
h3 { font-size: 1.05rem; font-weight: 600; line-height: 1.2; }
a { color: var(--primary-600); text-decoration: none; }
a:hover { color: var(--primary-700); }

.container { width: 100%; max-width: 1200px; margin: 0 auto; padding: 0 20px; }
.main { flex: 1; padding: 28px 0 48px; }

/* Topbar */
.topbar {
    position: sticky; top: 0; z-index: 50;
    background: var(--header-bg);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid var(--border);
}
.topbar-inner {
    max-width: 1200px; margin: 0 auto; padding: 10px 20px;
    display: flex; align-items: center; gap: 24px;
}
.brand { display: flex; align-items: center; gap: 10px; color: var(--text); font-weight: 700; }
.brand-mark {
    display: inline-flex; align-items: center; justify-content: center;
    width: 34px; height: 34px; border-radius: var(--radius-md);
    background: linear-gradient(135deg, var(--primary-500), var(--primary-700));
    color: #fff; font-size: 0.8rem; letter-spacing: 0.5px;
}
.main-nav { display: flex; gap: 4px; flex: 1; }
.main-nav a {
    padding: 8px 12px; border-radius: var(--radius-sm);
    color: var(--text-muted); font-weight: 500; font-size: 0.95rem;
    transition: background 0.15s ease, color 0.15s ease;
}
.main-nav a:hover { background: var(--neutral-100); color: var(--text); }
[data-theme='dark'] .main-nav a:hover { background: var(--border); }
.topbar-actions { display: flex; align-items: center; gap: 10px; margin-left: auto; }

.icon-btn {
    position: relative; display: inline-flex; align-items: center; justify-content: center;
    width: 38px; height: 38px; border: 1px solid var(--border); border-radius: var(--radius-md);
    background: var(--surface); color: var(--text-muted); cursor: pointer;
    transition: color 0.15s ease, border-color 0.15s ease;
}
.icon-btn:hover { color: var(--text); border-color: var(--primary-500); }
.icon-sun { display: none; }
.icon-moon { display: block; }
[data-theme='dark'] .icon-sun { display: block; }
[data-theme='dark'] .icon-moon { display: none; }

.badge-dot {
    position: absolute; top: -6px; right: -6px;
    background: var(--danger); color: #fff; font-size: 0.65rem; font-weight: 700;
    min-width: 18px; height: 18px; padding: 0 4px; border-radius: 9px;
    display: inline-flex; align-items: center; justify-content: center;
}

.dropdown { position: relative; }
.user-chip {
    display: flex; align-items: center; gap: 8px; cursor: pointer;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); padding: 6px 10px; color: var(--text);
    font: inherit; transition: border-color 0.15s ease;
}
.user-chip:hover { border-color: var(--primary-500); }
.avatar-initials {
    display: inline-flex; align-items: center; justify-content: center;
    width: 28px; height: 28px; border-radius: 50%;
    background: var(--primary-100); color: var(--primary-700);
    font-size: 0.8rem; font-weight: 700;
}
[data-theme='dark'] .avatar-initials { background: var(--primary-700); color: #fff; }
.avatar-initials.small { width: 22px; height: 22px; font-size: 0.7rem; }
.dropdown-menu {
    position: absolute; right: 0; top: calc(100% + 6px); min-width: 180px;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-md); box-shadow: var(--shadow-md);
    padding: 6px; display: flex; flex-direction: column; z-index: 60;
}
.dropdown-menu a, .dropdown-menu button {
    text-align: left; padding: 8px 10px; border-radius: var(--radius-sm);
    color: var(--text); font: inherit; background: none; border: none; cursor: pointer;
}
.dropdown-menu a:hover, .dropdown-menu button:hover { background: var(--neutral-100); }
[data-theme='dark'] .dropdown-menu a:hover, [data-theme='dark'] .dropdown-menu button:hover { background: var(--border); }
.link-danger { color: var(--danger) !important; }

/* Messages */
.messages { margin-top: 16px; display: flex; flex-direction: column; gap: 8px; }
.alert {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 14px; border-radius: var(--radius-md); font-size: 0.92rem;
    border: 1px solid var(--border); background: var(--surface);
    animation: slide-down 0.25s ease;
}
.alert-success { border-color: var(--success); color: var(--success); }
.alert-error, .alert-danger { border-color: var(--danger); color: var(--danger); }
.alert-warning { border-color: var(--warning); color: var(--warning); }
.alert-close { background: none; border: none; font-size: 1.1rem; cursor: pointer; color: inherit; }

/* Buttons */
.btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    padding: 9px 16px; border-radius: var(--radius-md); border: 1px solid transparent;
    font: inherit; font-weight: 600; font-size: 0.92rem; cursor: pointer;
    transition: transform 0.1s ease, box-shadow 0.15s ease, background 0.15s ease;
}
.btn:active { transform: translateY(1px); }
.btn-primary { background: var(--primary-600); color: #fff; }
.btn-primary:hover { background: var(--primary-700); color: #fff; box-shadow: var(--shadow-md); }
.btn-secondary { background: var(--primary-50); color: var(--primary-700); border-color: var(--primary-100); }
.btn-secondary:hover { background: var(--primary-100); }
[data-theme='dark'] .btn-secondary { background: var(--border); color: var(--primary-300); border-color: var(--border); }
.btn-ghost { background: transparent; color: var(--text-muted); border-color: var(--border); }
.btn-ghost:hover { color: var(--text); border-color: var(--neutral-400); }
.btn-danger { background: var(--danger); color: #fff; }
.btn-danger:hover { background: #b91c1c; color: #fff; }
.btn-danger-ghost { background: transparent; color: var(--danger); border-color: var(--danger); }
.btn-danger-ghost:hover { background: rgba(220, 38, 38, 0.08); }
.btn-block { width: 100%; }
.btn-row { display: flex; gap: 10px; flex-wrap: wrap; }
.link-btn { background: none; border: none; color: var(--primary-600); cursor: pointer; font: inherit; padding: 0; }

/* Page head */
.page-head {
    display: flex; align-items: flex-start; justify-content: space-between;
    gap: 16px; margin-bottom: 24px; flex-wrap: wrap;
}
.page-sub { color: var(--text-muted); margin-top: 4px; }

/* Panels and cards */
.panel {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 20px; box-shadow: var(--shadow-sm);
    margin-bottom: 20px;
}
.panel-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; }
.panel-title { margin-bottom: 12px; }
.panel-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.card-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
.card {
    display: block; background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 20px; color: var(--text);
    box-shadow: var(--shadow-sm); transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); color: var(--text); }
.project-card h3 { margin-bottom: 8px; }
.card-foot { display: flex; align-items: center; justify-content: space-between; margin-top: 14px; }

/* Tables */
.table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
.table th {
    text-align: left; padding: 10px 12px; color: var(--text-muted);
    font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em;
    border-bottom: 2px solid var(--border);
}
.table td { padding: 12px; border-bottom: 1px solid var(--border); vertical-align: middle; }
.table tbody tr { transition: background 0.12s ease; }
.table tbody tr:hover { background: var(--neutral-50); }
[data-theme='dark'] .table tbody tr:hover { background: var(--border); }

/* Badges */
.badge {
    display: inline-flex; align-items: center; padding: 3px 10px;
    border-radius: 999px; font-size: 0.75rem; font-weight: 600; white-space: nowrap;
}
.badge-neutral { background: var(--neutral-100); color: var(--text-muted); }
[data-theme='dark'] .badge-neutral { background: var(--border); }
.badge-todo { background: var(--neutral-100); color: var(--neutral-600); }
[data-theme='dark'] .badge-todo { background: var(--border); color: var(--text-muted); }
.badge-in_progress { background: #dbeafe; color: #1d4ed8; }
.badge-review { background: #fef3c7; color: #92400e; }
.badge-done { background: #d1fae5; color: #047857; }
.badge-priority-low { background: var(--neutral-100); color: var(--neutral-600); }
[data-theme='dark'] .badge-priority-low { background: var(--border); }
.badge-priority-medium { background: #dbeafe; color: #1d4ed8; }
.badge-priority-high { background: #ffedd5; color: #c2410c; }
.badge-priority-urgent { background: #fee2e2; color: #b91c1c; }

/* Forms */
.form-group { margin-bottom: 16px; }
.form-group label { display: block; font-weight: 600; font-size: 0.88rem; margin-bottom: 6px; }
.form-page { max-width: 560px; margin: 0 auto; }
.form-page h1 { margin-bottom: 20px; }
input[type='text'], input[type='email'], input[type='password'], input[type='search'],
input[type='date'], input[type='number'], select, textarea {
    width: 100%; padding: 10px 12px; border: 1px solid var(--border);
    border-radius: var(--radius-md); background: var(--surface); color: var(--text);
    font: inherit; transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
input:focus, select:focus, textarea:focus {
    outline: none; border-color: var(--primary-500);
    box-shadow: 0 0 0 3px rgba(20, 163, 127, 0.15);
}
.errorlist { color: var(--danger); font-size: 0.85rem; margin-top: 4px; list-style: none; }
.helptext { color: var(--text-muted); font-size: 0.8rem; }

/* Item lists */
.item-list { list-style: none; }
.item-list li { border-bottom: 1px solid var(--border); }
.item-list li:last-child { border-bottom: none; }
.item-list a {
    display: flex; align-items: center; justify-content: space-between;
    gap: 12px; padding: 12px 4px; color: var(--text); flex-wrap: wrap;
}
.item-list a:hover { color: var(--primary-600); }

/* Empty state, errors, footer */
.empty-state {
    text-align: center; padding: 60px 20px; background: var(--surface);
    border: 1px dashed var(--border); border-radius: var(--radius-lg);
}
.empty-state .btn { margin-top: 16px; }
.error-page { text-align: center; padding: 80px 20px; }
.error-page h1 { font-size: 4rem; color: var(--primary-600); }
.error-page p { color: var(--text-muted); margin: 12px 0 24px; }
.footer {
    border-top: 1px solid var(--border); padding: 20px 0;
    color: var(--text-muted); font-size: 0.85rem; text-align: center;
}

/* Utilities */
.muted { color: var(--text-muted); }
.small { font-size: 0.82rem; }
.text-danger { color: var(--danger); }
.hidden-csrf { display: none; }

@keyframes slide-down {
    from { opacity: 0; transform: translateY(-6px); }
    to { opacity: 1; transform: translateY(0); }
}
''')

add("static/css/dashboard.css", r'''
.stat-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px; margin-bottom: 20px;
}
.stat-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 18px 20px; box-shadow: var(--shadow-sm);
    display: flex; flex-direction: column; gap: 6px;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
.stat-label {
    font-size: 0.78rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.05em; color: var(--text-muted);
}
.stat-value { font-size: 1.9rem; font-weight: 700; line-height: 1; }

.progress-track {
    height: 12px; background: var(--neutral-100); border-radius: 999px;
    overflow: hidden; border: 1px solid var(--border);
}
[data-theme='dark'] .progress-track { background: var(--border); }
.progress-fill {
    height: 100%; width: 0; border-radius: 999px;
    background: linear-gradient(90deg, var(--primary-500), var(--primary-300));
    transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1);
}
.progress-caption { margin-top: 8px; color: var(--text-muted); font-size: 0.88rem; }
''')

add("static/css/auth.css", r'''
.auth-wrap {
    display: flex; align-items: center; justify-content: center;
    padding: 40px 0; min-height: 60vh;
}
.auth-card {
    width: 100%; max-width: 420px; background: var(--surface);
    border: 1px solid var(--border); border-radius: var(--radius-lg);
    padding: 32px; box-shadow: var(--shadow-md);
}
.auth-card h1 { margin-bottom: 6px; }
.auth-subtitle { color: var(--text-muted); margin-bottom: 24px; font-size: 0.93rem; }
.auth-alt { margin-top: 18px; text-align: center; color: var(--text-muted); font-size: 0.9rem; }
''')

add("static/css/tasks.css", r'''
/* Task filters */
.filter-bar {
    display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 14px 16px;
}
.filter-bar input[type='search'] { flex: 1; min-width: 180px; }
.filter-bar select { width: auto; }

/* Task detail */
.task-layout { display: grid; grid-template-columns: 2fr 1fr; gap: 20px; }
.meta-list { display: flex; flex-direction: column; gap: 10px; }
.meta-list div { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.meta-list dt { color: var(--text-muted); font-size: 0.85rem; font-weight: 600; }

/* Comments */
.comment-list { list-style: none; margin-bottom: 16px; }
.comment {
    padding: 12px 14px; background: var(--bg); border: 1px solid var(--border);
    border-radius: var(--radius-md); margin-bottom: 10px;
}
.comment-head { display: flex; gap: 10px; align-items: baseline; margin-bottom: 4px; }
.comment-form { display: flex; flex-direction: column; gap: 10px; align-items: flex-start; }

/* Kanban */
.kanban {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px;
    align-items: start;
}
.kanban-column {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 12px; min-height: 300px;
    transition: background 0.15s ease, border-color 0.15s ease;
}
.kanban-column.is-dragover {
    border-color: var(--primary-500);
    background: var(--primary-50);
}
[data-theme='dark'] .kanban-column.is-dragover { background: rgba(20, 163, 127, 0.08); }
.kanban-column-head {
    display: flex; align-items: center; justify-content: space-between;
    padding: 4px 6px 12px; border-bottom: 2px solid var(--border); margin-bottom: 12px;
}
.kanban-column-head h2 { font-size: 0.95rem; }
.kanban-column-body { display: flex; flex-direction: column; gap: 10px; min-height: 60px; }
.task-card {
    display: flex; flex-direction: column; gap: 8px;
    background: var(--bg); border: 1px solid var(--border);
    border-radius: var(--radius-md); padding: 12px; color: var(--text);
    cursor: grab; box-shadow: var(--shadow-sm);
    transition: transform 0.12s ease, box-shadow 0.12s ease, opacity 0.12s ease;
}
.task-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); color: var(--text); }
.task-card.is-dragging { opacity: 0.5; cursor: grabbing; }
.task-card-title { font-weight: 600; font-size: 0.92rem; }
.task-card-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

/* Calendar */
.calendar { border: 1px solid var(--border); border-radius: var(--radius-md); overflow: hidden; }
.calendar-head, .calendar-row { display: grid; grid-template-columns: repeat(7, 1fr); }
.calendar-head div {
    padding: 10px; text-align: center; font-size: 0.75rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted);
    background: var(--neutral-100); border-bottom: 1px solid var(--border);
}
[data-theme='dark'] .calendar-head div { background: var(--border); }
.calendar-cell {
    min-height: 96px; padding: 6px; border-bottom: 1px solid var(--border);
    border-right: 1px solid var(--border); display: flex; flex-direction: column; gap: 4px;
}
.calendar-cell:nth-child(7) { border-right: none; }
.calendar-row:last-child .calendar-cell { border-bottom: none; }
.calendar-cell.is-outside { opacity: 0.45; background: var(--bg); }
.calendar-cell.is-today .calendar-day {
    background: var(--primary-600); color: #fff; border-radius: 50%;
}
.calendar-day {
    font-size: 0.78rem; font-weight: 600; width: 22px; height: 22px;
    display: inline-flex; align-items: center; justify-content: center;
}
.calendar-task {
    font-size: 0.72rem; padding: 3px 6px; border-radius: var(--radius-sm);
    background: var(--primary-50); color: var(--primary-700);
    border-left: 3px solid var(--primary-500);
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
[data-theme='dark'] .calendar-task { background: var(--border); color: var(--primary-300); }
.calendar-task.priority-high { border-left-color: var(--warning); }
.calendar-task.priority-urgent { border-left-color: var(--danger); }

/* Notifications */
.notification-item {
    display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
}
.notification-item.is-unread { font-weight: 600; }
.notification-item a { flex: 1; }
''')

add("static/css/responsive.css", r'''
@media (max-width: 960px) {
    .kanban { grid-template-columns: repeat(2, 1fr); }
    .task-layout { grid-template-columns: 1fr; }
    .panel-grid { grid-template-columns: 1fr; }
}

@media (max-width: 640px) {
    .topbar-inner { flex-wrap: wrap; gap: 10px; }
    .main-nav {
        order: 3; width: 100%; overflow-x: auto; padding-bottom: 4px;
    }
    .main-nav a { white-space: nowrap; }
    .kanban { grid-template-columns: 1fr; }
    .page-head { flex-direction: column; align-items: stretch; }
    .page-head .btn-row { justify-content: flex-start; }
    .table { display: block; overflow-x: auto; }
    .stat-grid { grid-template-columns: repeat(2, 1fr); }
    .calendar-head div { padding: 6px 2px; font-size: 0.65rem; }
    .calendar-cell { min-height: 64px; }
}
''')

# ---------------------------------------------------------------------------
# 10. Static assets - JavaScript
# ---------------------------------------------------------------------------

add("static/js/theme.js", r'''
(function () {
    'use strict';

    var STORAGE_KEY = 'taskflow-theme';

    function applyTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        document.querySelectorAll('#theme-toggle').forEach(function (btn) {
            btn.classList.toggle('is-dark', theme === 'dark');
        });
    }

    var stored = null;
    try { stored = localStorage.getItem(STORAGE_KEY); } catch (error) { stored = null; }
    if (stored === 'dark' || stored === 'light') {
        applyTheme(stored);
    } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        applyTheme('dark');
    }

    document.addEventListener('DOMContentLoaded', function () {
        var toggle = document.getElementById('theme-toggle');
        if (!toggle) return;
        toggle.addEventListener('click', function () {
            var current = document.documentElement.getAttribute('data-theme') || 'light';
            var next = current === 'dark' ? 'light' : 'dark';
            applyTheme(next);
            try { localStorage.setItem(STORAGE_KEY, next); } catch (error) { /* storage unavailable */ }
        });
    });
})();
''')

add("static/js/main.js", r'''
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        // Dropdown menus
        document.querySelectorAll('[data-dropdown]').forEach(function (dropdown) {
            var toggle = dropdown.querySelector('[data-dropdown-toggle]');
            var menu = dropdown.querySelector('.dropdown-menu');
            if (!toggle || !menu) return;
            toggle.addEventListener('click', function (event) {
                event.stopPropagation();
                menu.hidden = !menu.hidden;
            });
            document.addEventListener('click', function (event) {
                if (!dropdown.contains(event.target)) menu.hidden = true;
            });
        });

        // Dismissible alerts
        document.querySelectorAll('[data-dismiss]').forEach(function (button) {
            button.addEventListener('click', function () {
                var alert = button.closest('.alert');
                if (alert) alert.remove();
            });
        });

        // Auto-hide alerts after 6 seconds
        setTimeout(function () {
            document.querySelectorAll('.alert').forEach(function (alert) {
                alert.style.transition = 'opacity 0.4s ease';
                alert.style.opacity = '0';
                setTimeout(function () { alert.remove(); }, 400);
            });
        }, 6000);
    });
})();
''')

add("static/js/dashboard.js", r'''
(function () {
    'use strict';

    function animateProgressBars() {
        document.querySelectorAll('[data-progress]').forEach(function (bar) {
            var value = parseInt(bar.getAttribute('data-progress'), 10) || 0;
            requestAnimationFrame(function () {
                bar.style.width = Math.min(Math.max(value, 0), 100) + '%';
            });
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', animateProgressBars);
    } else {
        animateProgressBars();
    }
})();
''')

add("static/js/tasks.js", r'''
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        // Auto-submit filter form when a select changes
        var filterForm = document.querySelector('[data-auto-submit]');
        if (filterForm) {
            filterForm.querySelectorAll('select').forEach(function (select) {
                select.addEventListener('change', function () {
                    filterForm.submit();
                });
            });
        }

        // Confirmation on delete buttons
        document.querySelectorAll('form[action*="/delete/"]').forEach(function (form) {
            form.addEventListener('submit', function (event) {
                if (!window.confirm('Are you sure? This cannot be undone.')) {
                    event.preventDefault();
                }
            });
        });
    });
})();
''')

add("static/js/kanban.js", r'''
(function () {
    'use strict';

    function getCookie(name) {
        var match = document.cookie.match(new RegExp('(^|;\\s*)' + name + '=([^;]*)'));
        return match ? decodeURIComponent(match[2]) : '';
    }

    function getCsrfToken() {
        var hidden = document.querySelector('.hidden-csrf [name=csrfmiddlewaretoken]');
        return hidden ? hidden.value : getCookie('csrftoken');
    }

    document.addEventListener('DOMContentLoaded', function () {
        var board = document.querySelector('[data-kanban]');
        if (!board) return;
        var csrfToken = getCsrfToken();
        var draggedCard = null;

        function updateStatus(card, status) {
            var taskId = card.getAttribute('data-task-id');
            fetch('/api/tasks/' + taskId + '/', {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken
                },
                body: JSON.stringify({ status: status })
            }).then(function (response) {
                if (!response.ok) throw new Error('Request failed: ' + response.status);
                window.location.reload();
            }).catch(function (error) {
                window.alert('Could not update the task. Please try again.');
                window.location.reload();
            });
        }

        board.querySelectorAll('.task-card').forEach(function (card) {
            card.addEventListener('dragstart', function () {
                draggedCard = card;
                card.classList.add('is-dragging');
            });
            card.addEventListener('dragend', function () {
                card.classList.remove('is-dragging');
                draggedCard = null;
            });
        });

        board.querySelectorAll('.kanban-column').forEach(function (column) {
            column.addEventListener('dragover', function (event) {
                event.preventDefault();
                column.classList.add('is-dragover');
            });
            column.addEventListener('dragleave', function () {
                column.classList.remove('is-dragover');
            });
            column.addEventListener('drop', function (event) {
                event.preventDefault();
                column.classList.remove('is-dragover');
                if (!draggedCard) return;
                var status = column.getAttribute('data-status');
                var body = column.querySelector('.kanban-column-body');
                body.appendChild(draggedCard);
                updateStatus(draggedCard, status);
            });
        });
    });
})();
''')

# ---------------------------------------------------------------------------
# 11. Supporting directories
# ---------------------------------------------------------------------------

add("static/images/.gitkeep", '')
add("media/profiles/.gitkeep", '')

# ---------------------------------------------------------------------------
# Generator engine
# ---------------------------------------------------------------------------

EMPTY_ALLOWED = {
    "accounts/__init__.py", "projects/__init__.py", "tasks/__init__.py",
    "dashboard/__init__.py", "api/__init__.py", "config/__init__.py",
    "static/images/.gitkeep", "media/profiles/.gitkeep",
    "accounts/migrations/__init__.py", "projects/migrations/__init__.py",
    "tasks/migrations/__init__.py",
}

SANITY_CHECKS = [
    ("config/settings.py", "AUTH_USER_MODEL = 'accounts.User'"),
    ("config/settings.py", "'rest_framework'"),
    ("config/urls.py", "include('api.urls')"),
    ("config/urls.py", "include('accounts.urls')"),
    ("accounts/models.py", "class User(AbstractUser)"),
    ("api/urls.py", "router.register('tasks'"),
    ("templates/base.html", "{% url 'dashboard:home' %}"),
    ("static/js/kanban.js", "api/tasks/"),
]


def prompt_overwrite(root: Path) -> bool:
    """Ask the user before replacing an existing project."""
    print()
    print("WARNING: the directory '%s' already exists and is not empty." % root)
    print("Generating again will overwrite files with the same names.")
    answer = input("Overwrite existing files? [y/N] ").strip().lower()
    return answer in ('y', 'yes')


def generate(root: Path) -> None:
    print("Generating TaskFlow in: %s" % root.resolve())
    print("-" * 60)
    current_parent = None
    for relative_path, content in FILES:
        target = root / relative_path
        parent = target.parent
        if parent != current_parent:
            parent.mkdir(parents=True, exist_ok=True)
            current_parent = parent
        try:
            target.write_text(content, encoding="utf-8")
        except OSError as error:
            print("FAILED to write %s: %s" % (relative_path, error))
            raise SystemExit(1)
        print("  created  %s" % relative_path)
    print("-" * 60)
    print("Wrote %d files." % len(FILES))


def verify(root: Path) -> bool:
    print()
    print("Verifying generated project...")
    problems = []

    missing = [rel for rel, _ in FILES if not (root / rel).is_file()]
    if missing:
        problems.append("missing files: %s" % ", ".join(missing))

    empty = [
        rel for rel, _ in FILES
        if rel not in EMPTY_ALLOWED and (root / rel).stat().st_size == 0
    ]
    if empty:
        problems.append("unexpectedly empty files: %s" % ", ".join(empty))

    for relative_path, needle in SANITY_CHECKS:
        target = root / relative_path
        if target.is_file() and needle not in target.read_text(encoding="utf-8"):
            problems.append(
                "sanity check failed: %s does not contain %r" % (relative_path, needle)
            )

    if problems:
        print("Verification found problems:")
        for problem in problems:
            print("  - %s" % problem)
        return False
    print("Verification passed: structure, files and key wiring are in place.")
    return True


def maybe_run_django(root: Path) -> None:
    """Run Django system checks and tests if the environment allows it."""
    print()
    python = sys.executable
    try:
        probe = subprocess.run(
            [python, "-c", "import django, rest_framework, django_filters, PIL"],
            capture_output=True, text=True, cwd=str(root), timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print("Skipping Django checks (could not probe environment: %s)" % error)
        return
    if probe.returncode != 0:
        print("Skipping Django checks: dependencies are not installed yet.")
        return

    for title, command in (
        ("Django system checks", [python, "manage.py", "check"]),
        ("Automated tests", [python, "manage.py", "test", "--verbosity", "1"]),
    ):
        print()
        print("Running %s..." % title)
        try:
            result = subprocess.run(command, cwd=str(root), timeout=600)
        except (OSError, subprocess.TimeoutExpired) as error:
            print("%s could not run: %s" % (title, error))
            continue
        if result.returncode == 0:
            print("%s: PASSED" % title)
        else:
            print("%s: FAILED (exit code %s)" % (title, result.returncode))


def main() -> int:
    root = Path(__file__).resolve().parent / ROOT_NAME

    print("=" * 60)
    print("TaskFlow project generator")
    print("=" * 60)

    if root.exists() and any(root.iterdir()) and not FORCE:
        if not prompt_overwrite(root):
            print("Aborted. No files were written.")
            return 1
        print()

    try:
        generate(root)
    except SystemExit:
        return 1

    ok = verify(root)

    print()
    print("=" * 60)
    print("Next steps")
    print("=" * 60)
    print("  cd %s" % ROOT_NAME)
    print("  python -m venv venv")
    print("  venv\\Scripts\\activate        (Windows)")
    print("  source venv/bin/activate      (macOS / Linux)")
    print("  pip install -r requirements.txt")
    print("  python manage.py makemigrations")
    print("  python manage.py migrate")
    print("  python manage.py createsuperuser")
    print("  python manage.py runserver")
    print()
    print("Then open http://127.0.0.1:8000/ in your browser.")

    maybe_run_django(root)

    print()
    print("Done. Project generated in: %s" % root.resolve())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
