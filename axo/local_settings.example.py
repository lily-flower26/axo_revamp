# Settings for running the site on your own laptop. Copy this file:
#   cp axo/local_settings.example.py axo/local_settings.py
#
# Never commit local_settings.py. Git ignores it on purpose.
# The server has its own copy with the real passwords. See DEPLOY.md.

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEBUG = True

# Fine for a laptop. The server uses a long random key that only it knows.
SECRET_KEY = 'local-development-only'

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}

# Print emails in the terminal instead of sending them.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
