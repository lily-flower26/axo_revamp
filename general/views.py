from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from .models import Sister

# TODO: Add a Q&A w/ alums section?

##########################
##### HELPER METHODS #####
##########################

# Returns dictionary with user and sister if someone is logged in.
def get_context(request):
  context = {}
  context['user'] = request.user
  if request.user.is_authenticated():
    try:
      context['sister'] = Sister.objects.get(user=request.user)
    except:
      pass
  return context

# Returns the current sister logged in, if there is one.
def get_sister(request):
  context = get_context(request)
  if context.get('sister'):
    return context['sister']
  else:
    return None


# How many upcoming events the home page lists.
HOME_UPCOMING_EVENTS = 5


def index(request):
  sister = get_sister(request)
  if sister is None:
    # Logged out, or an account with no Sister record (like an admin account).
    return render(request, 'general/index.html', {})
  context = {'sister': sister}
  context.update(get_home_summary(sister))
  if request.user.is_superuser:
    from attendance.models import Excuse
    context['pending_excuse_count'] = Excuse.objects.filter(status=Excuse.PENDING).count()
  return render(request, 'general/home.html', context)


# This semester's attendance and upcoming events for the home page.
def get_home_summary(sister):
  # Imported here because attendance depends on this app.
  from attendance.models import Event, Excuse, Semester
  from attendance.views import calculate_percentage, format_percentage, get_excuse

  semester = Semester.objects.first()  # Newest, by the model's ordering
  if semester is None:
    return {}

  goal = getattr(settings, 'ATTENDANCE_GOAL', 0.85)
  summary = {'semester': semester, 'goal_percent': int(round(goal * 100))}

  fraction = calculate_percentage(sister, semester.id)
  if isinstance(fraction, float):
    summary['percentage'] = format_percentage(fraction)
    summary['meter_percent'] = min(int(round(fraction * 100)), 100)
    if fraction >= goal:
      summary['standing'] = 'good'
    elif fraction >= goal - 0.10:
      summary['standing'] = 'warn'
    else:
      summary['standing'] = 'bad'
  else:
    summary['no_percentage_message'] = fraction

  # Mandatory events, plus any event this sister was made required for.
  upcoming = (Event.objects
              .filter(semester=semester, date__gt=timezone.now())
              .filter(Q(is_mandatory=True) | Q(sisters_required=sister))
              .distinct().order_by('date')[:HOME_UPCOMING_EVENTS])
  summary['upcoming'] = [{'event': e, 'excuse': get_excuse(e, sister)} for e in upcoming]

  summary['used_freebie'] = Excuse.objects.filter(
      sister=sister, is_freebie=True, event__semester=semester).exists()
  return summary

def credits(request):
  return render(request, 'general/credits.html', {})

def meme(request):
  return render(request, 'general/shh.html', {})

@login_required
def resources(request):
  # TODO: Move to resources app
  return render(request, 'general/resources-index.html', {})