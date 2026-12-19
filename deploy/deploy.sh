#!/bin/bash
# Updates the live site to the newest master. Run it on the scripts server:
#   bash /mit/axo/Scripts/django/axo/deploy/deploy.sh
# It stops at the first problem.

# Everything is in a function so bash has read the whole file before git
# replaces it with a newer version.
main() {
  set -euo pipefail
  cd "$(dirname "${BASH_SOURCE[0]}")/.."

  if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "STOPPED: someone edited files on the server. Nothing was changed."
    git status --short --untracked-files=no
    exit 1
  fi

  local before
  before="$(git rev-parse --short HEAD)"
  git fetch origin
  git merge --ff-only origin/master

  python manage.py check
  python manage.py migrate --noinput
  python manage.py collectstatic --noinput | tail -1

  # A changed folder is the signal for the running site to reload.
  touch .

  echo
  echo "Done: $before -> $(git rev-parse --short HEAD). Now check axo-sisters.mit.edu."
  echo "To undo the code change: git reset --hard $before && touch ."
}

main "$@"
exit
