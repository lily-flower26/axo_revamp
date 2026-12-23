from __future__ import print_function

from django.core.management.base import BaseCommand
from django.db.models import Count

from attendance.models import Excuse


class Command(BaseCommand):
  help = ('Lists sisters with more than one excuse for the same event. '
          'With --delete-older, keeps only the newest of each.')

  def add_arguments(self, parser):
    parser.add_argument('--delete-older', action='store_true',
                        help='Delete all but the newest excuse in each group.')

  def handle(self, *args, **options):
    groups = (Excuse.objects.values('event', 'sister')
              .annotate(n=Count('id')).filter(n__gt=1))
    if not groups:
      print('No duplicate excuses.')
      return
    for group in groups:
      excuses = list(Excuse.objects.filter(event=group['event'], sister=group['sister'])
                     .order_by('-id'))
      print('%s | %s: %d excuses (keeping #%d, %s)' % (
          excuses[0].sister, excuses[0].event, len(excuses),
          excuses[0].id, excuses[0].get_status_display()))
      if options['delete_older']:
        for old in excuses[1:]:
          old.delete()
    if not options['delete_older']:
      print('Run again with --delete-older to keep only the newest of each.')
