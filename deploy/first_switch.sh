#!/bin/bash
# One-time switch from the old setup (passwords typed into settings.py) to the
# new one (passwords in axo/local_settings.py, code from the chapter's repo).
# See DEPLOY.md for how to run it. It stops at the first problem.

main() {
  set -euo pipefail
  local repo="${REPO:-https://github.com/lily-flower26/axo_revamp.git}"
  local site="${SITE:-/mit/axo/Scripts/django/axo}"
  local saved="$site.before-p0"
  local old_commit tmp plan
  cd "$site"

  if [ -e axo/local_settings.py ] || [ -e "$saved" ]; then
    echo "STOPPED: this has already been run (or started). Nothing was changed."
    exit 1
  fi

  echo "1/6 Getting the new code"
  git fetch "$repo" master
  if ! git merge-base --is-ancestor HEAD FETCH_HEAD; then
    echo "STOPPED: the server has commits the new repo doesn't. Nothing was changed."
    exit 1
  fi

  echo "2/6 Checking that every edit made on the server is in the new code"
  local file bad=0
  while IFS= read -r file; do
    [ "$file" = "axo/settings.py" ] && continue
    if [ "$(git hash-object "$file")" != "$(git rev-parse "FETCH_HEAD:$file" 2>/dev/null)" ]; then
      echo "  not in the new code: $file"
      bad=1
    fi
  done < <(git diff --name-only HEAD; git ls-files --others --exclude-standard)
  if [ "$bad" = 1 ]; then
    echo "STOPPED: those edits would be lost. Nothing was changed."
    exit 1
  fi

  echo "3/6 Saving a copy of the old site at $saved"
  mkdir -m 700 "$saved"
  trap 'mv "$saved" "$saved.failed-$(date +%s)"; rm -f axo/local_settings.py; echo "STOPPED: the live site was not changed."' ERR
  cp -R . "$saved/"
  old_commit="$(git rev-parse HEAD)"

  echo "4/6 Moving the passwords into axo/local_settings.py"
  tmp="$(mktemp)"
  git show FETCH_HEAD:deploy/make_local_settings.py > "$tmp"
  python "$tmp" axo/settings.py axo/local_settings.py
  rm -f "$tmp"

  echo "5/6 Switching to the new code"
  # From here on, any failure puts the old site back.
  trap 'echo "FAILED: putting the old site back."; git reset -q --hard "$old_commit"; rm -f axo/local_settings.py; cp -R "$saved/." .; touch .; echo "The old site is back. Copy everything above and send it to whoever is helping."' ERR
  # Safe: step 2 checked that the new code already has every server edit.
  git reset -q --hard FETCH_HEAD
  git remote set-url origin "$repo"
  git fetch -q origin

  echo "6/6 Checking the site"
  python manage.py check
  plan="$(python manage.py showmigrations --plan)"
  if echo "$plan" | grep '^\[ \]'; then
    echo "The database hasn't had the changes listed above, which wasn't expected."
    false
  fi
  python manage.py collectstatic --noinput | tail -1
  trap - ERR
  touch .

  echo
  echo "Done. Everyone is logged out once. Log back in at axo-sisters.mit.edu and check your attendance."
}

main "$@"
exit
