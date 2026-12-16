import os
from django1.settings import *
INSTALLED_APPS = INSTALLED_APPS + ['plus']
MIDDLEWARE = MIDDLEWARE + ['plus.guard.Guard']
ROOT_URLCONF = 'plus.urls'
AI_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
AI_MODEL = os.environ.get('AI_MODEL', 'claude-sonnet-5-5')
