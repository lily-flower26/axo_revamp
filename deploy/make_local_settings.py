"""
Writes axo/local_settings.py on the server from the passwords already in the
old axo/settings.py, plus a brand new SECRET_KEY. Needed only once, when moving
from the old settings.py to the new one. Prints no passwords.

Usage: python make_local_settings.py OLD_SETTINGS.py NEW_LOCAL_SETTINGS.py
"""
from __future__ import print_function, unicode_literals

import io
import os
import pprint
import random
import string
import sys

KEEP = ['DATABASES', 'ALLOWED_HOSTS', 'STATIC_ROOT', 'EMAIL_HOST_PASSWORD']


def main(old_path, new_path):
    if os.path.exists(new_path):
        sys.exit('%s already exists, so nothing was changed.' % new_path)

    old = {'__file__': os.path.abspath(old_path), '__name__': 'old_settings'}
    with open(old_path, 'rb') as f:
        # dont_inherit: read the old file as plain Python 2, not with this file's
        # unicode_literals.
        exec(compile(f.read(), old_path, 'exec', 0, True), old)

    missing = [name for name in KEEP if not old.get(name)]
    if missing:
        sys.exit('Missing from the old settings: ' + ', '.join(missing))
    passwords = [old['DATABASES']['default'].get('PASSWORD'), old['EMAIL_HOST_PASSWORD']]
    if '[redacted]' in passwords:
        sys.exit('The old settings have a placeholder instead of a real password.')

    chars = string.ascii_letters + string.digits + '-_=+'
    key = ''.join(random.SystemRandom().choice(chars) for _ in range(50))

    lines = [
        '# -*- coding: utf-8 -*-',
        '# Server-only settings, with real passwords. Never commit or share this file.',
        '',
        'DEBUG = False',
        'SECRET_KEY = %r' % str(key),
    ]
    lines += ['%s = %s' % (name, pprint.pformat(old[name])) for name in KEEP]

    # Create the file readable only by its owner.
    fd = os.open(new_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with io.open(fd, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('Wrote %s with a new SECRET_KEY.' % new_path)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
