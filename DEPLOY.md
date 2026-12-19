# Deploying axo-sisters.mit.edu

Never edit code on the server. Change it on GitHub through a pull request, then deploy.

## Every deploy

```bash
ssh YOURKERB@athena.dialup.mit.edu
ssh -k axo@scripts
bash /mit/axo/Scripts/django/axo/deploy/deploy.sh
```

This needs your kerb to be on the `axo-acl` list. Someone already on it can add you from Athena with `blanche axo-acl -a YOURKERB`.

The script downloads the newest `master`, updates the database and copies the static files. If something looks wrong, it prints a command that puts the previous code back. That command doesn't undo database changes, so back up the database before any deploy that includes a new migration.

If the site still shows the old version after a few minutes, email scripts@mit.edu and ask them to restart the Django site in the `axo` locker.

## First switch to this repo (once)

The old server had its passwords typed into `axo/settings.py`. This moves them to `axo/local_settings.py`, makes a new `SECRET_KEY`, and points the server at this repo. After logging in as above:

```bash
cd /mit/axo/Scripts/django/axo
git fetch https://github.com/lily-flower26/axo_revamp.git master
git show FETCH_HEAD:deploy/first_switch.sh > /tmp/axo_first_switch.sh && bash /tmp/axo_first_switch.sh
```

It stops without changing anything if the server has edits this repo doesn't. If a later step fails, it puts the old site back. The old site stays saved in `/mit/axo/Scripts/django/axo.before-p0`, which contains real passwords. Delete that folder once the new version has worked for a few days.

## Where things live

| What | Where |
|---|---|
| Code | `/mit/axo/Scripts/django/axo` |
| Real passwords and `SECRET_KEY` | `axo/local_settings.py` in that folder, on the server only |
| Static files (CSS, images) | `/mit/axo/web_scripts/site-sisters/static` |
| Database | `axo+site-sisters3` on `sql.mit.edu`; browse it at sql.scripts.mit.edu/phpMyAdmin |
| Versions | Python 2.7.5, Django 1.10.5 |
