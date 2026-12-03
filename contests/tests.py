from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import Contest, Contestant


class ContestTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user('o@example.com', 'pw-12345', name='Org')

    def test_home_page_renders(self):
        self.assertContains(self.client.get(reverse('contest:home')), 'VoteAbhi')

    def test_create_requires_login(self):
        resp = self.client.get(reverse('contest:create-contest'))
        self.assertEqual(resp.status_code, 302)
        self.assertIn('login', resp.url)

    def test_create_and_join_contest(self):
        self.client.force_login(self.user)
        self.client.post(reverse('contest:create-contest'),
                         {'name': 'Class rep', 'description': 'd', 'max_contestants': 3})
        contest = Contest.objects.get()
        self.assertEqual(contest.organizer, self.user)
        self.client.post(reverse('contest:join-contest'),
                         {'contest_code': contest.contest_code, 'manifesto': 'Vote me'})
        self.assertEqual(Contestant.objects.filter(contest=contest, user=self.user).count(), 1)
