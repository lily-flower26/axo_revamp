# AXO sisters site

The internal website for the Alpha Chi Omega chapter at MIT: [axo-sisters.mit.edu](https://axo-sisters.mit.edu). It tracks attendance, excuses and points. The elections code is still here, but chapter doesn't use it and it is hidden from the menu.

## Run it on your laptop

Use Python 2.7, which is what the server runs.

```bash
pip install -r requirements.txt
cp axo/local_settings.example.py axo/local_settings.py
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Run the tests with `python manage.py test`.

## Passwords

Real passwords live only in `axo/local_settings.py` on the server, which git ignores. Never put one in any other file: the site was taken down once after a password leaked on GitHub.

## Deploy

See [DEPLOY.md](DEPLOY.md).
