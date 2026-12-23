import datetime

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from attendance.models import Event, Excuse, Semester
from .models import Sister


class HomePageTests(TestCase):
  def setUp(self):
    self.user = User.objects.create_user(username='amy', password='amyamyamy', first_name='Amy')
    self.sister = Sister.objects.create(user=self.user, status=Sister.ACTIVE, class_year=2028)
    self.semester = Semester.objects.create(term=Semester.SPRING, year=2027)

  def event(self, name, days, mandatory=True, points=20):
    return Event.objects.create(name=name, date=timezone.now() + datetime.timedelta(days=days),
                                points=points, semester=self.semester, is_mandatory=mandatory)

  def test_logged_out_sees_login_prompt(self):
    response = self.client.get('/')
    self.assertEqual(response.status_code, 200)
    self.assertContains(response, 'Log in')

  def test_shows_this_semesters_percentage(self):
    past = self.event('chapter', -2)
    past.sisters_required.add(self.sister)
    past.sisters_attended.add(self.sister)
    self.client.login(username='amy', password='amyamyamy')
    response = self.client.get('/')
    self.assertContains(response, 'Attendance this semester')
    self.assertEqual(response.context['percentage'], '100%')
    self.assertEqual(response.context['standing'], 'good')

  def test_upcoming_shows_mandatory_events_and_excuse_status(self):
    chapter = self.event('chapter', 2)
    self.event('social', 3, mandatory=False)
    Excuse.objects.create(event=chapter, sister=self.sister, text='exam')
    self.client.login(username='amy', password='amyamyamy')
    response = self.client.get('/')
    names = [item['event'].name for item in response.context['upcoming']]
    self.assertEqual(names, ['chapter'])
    self.assertContains(response, 'Excuse pending')

  def test_no_semester_does_not_crash(self):
    self.semester.delete()
    self.client.login(username='amy', password='amyamyamy')
    response = self.client.get('/')
    self.assertEqual(response.status_code, 200)

  def test_account_without_sister_record_still_loads(self):
    User.objects.create_superuser(username='admin', password='adminadmin', email='a@mit.edu')
    self.client.login(username='admin', password='adminadmin')
    self.assertEqual(self.client.get('/').status_code, 200)
