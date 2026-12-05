import io
from datetime import timedelta

import qrcode
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from accounts.utils import encode_data

from .models import Contest, Contestant, Vote


def qr_upload(email):
    buf = io.BytesIO()
    qrcode.make(encode_data(email)).save(buf, 'PNG')
    return SimpleUploadedFile('qr.png', buf.getvalue(), content_type='image/png')


class VotingBase(TestCase):
    def setUp(self):
        now = timezone.now()
        self.org = CustomUser.objects.create_user('org@example.com', 'pw-12345', name='Org')
        self.voter = CustomUser.objects.create_user('v@example.com', 'pw-12345', name='V')
        self.voter2 = CustomUser.objects.create_user('w@example.com', 'pw-12345', name='W')
        self.contest = Contest.objects.create(
            name='Rep', description='d', organizer=self.org, max_contestants=3,
            opens_at=now - timedelta(hours=1), closes_at=now + timedelta(hours=1))
        self.alice = Contestant.objects.create(user=self.org, contest=self.contest, name='Alice')
        self.bob = Contestant.objects.create(user=self.voter2, contest=self.contest, name='Bob')

    def verify(self, user, contest=None):
        self.client.force_login(user)
        contest = contest or self.contest
        return self.client.post(reverse('contest:verify-contest', args=[contest.id]),
                                {'qrcode': qr_upload(user.email)})

    def cast(self, candidate, contest=None):
        contest = contest or self.contest
        return self.client.post(reverse('contest:vote', args=[contest.id]), {'contestant': candidate.id})


class VoteFlowTests(VotingBase):
    def test_vote_after_qr_verification(self):
        resp = self.verify(self.voter)
        self.assertRedirects(resp, reverse('contest:vote', args=[self.contest.id]))
        self.cast(self.alice)
        self.assertEqual(Vote.objects.get().contestant, self.alice)

    def test_vote_without_verification_rejected(self):
        self.client.force_login(self.voter)
        resp = self.cast(self.alice)
        self.assertRedirects(resp, reverse('contest:verify-contest', args=[self.contest.id]),
                             fetch_redirect_response=False)
        self.assertEqual(Vote.objects.count(), 0)

    def test_someone_elses_qr_does_not_verify(self):
        self.client.force_login(self.voter)
        self.client.post(reverse('contest:verify-contest', args=[self.contest.id]),
                         {'qrcode': qr_upload(self.org.email)})
        self.cast(self.alice)
        self.assertEqual(Vote.objects.count(), 0)

    def test_verification_is_per_contest(self):
        other = Contest.objects.create(name='Other', description='d', organizer=self.org, max_contestants=1,
                                       opens_at=timezone.now() - timedelta(hours=1))
        Contestant.objects.create(user=self.org, contest=other, name='C')
        self.verify(self.voter, other)
        self.client.post(reverse('contest:vote', args=[self.contest.id]), {'contestant': self.alice.id})
        self.assertEqual(Vote.objects.filter(contest=self.contest).count(), 0)

    def test_double_vote_rejected_in_view(self):
        self.verify(self.voter)
        self.cast(self.alice)
        self.verify(self.voter)  # verify again, still only one vote allowed
        resp = self.cast(self.bob)
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(Vote.objects.filter(user=self.voter).count(), 1)

    def test_double_vote_rejected_by_database(self):
        Vote.objects.create(user=self.voter, contest=self.contest, contestant=self.alice)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Vote.objects.create(user=self.voter, contest=self.contest, contestant=self.bob)

    def test_vote_before_open_rejected(self):
        self.contest.opens_at = timezone.now() + timedelta(hours=1)
        self.contest.closes_at = timezone.now() + timedelta(hours=2)
        self.contest.save()
        self.verify(self.voter)
        self.assertEqual(self.cast(self.alice).status_code, 403)
        self.assertEqual(Vote.objects.count(), 0)

    def test_vote_after_close_rejected(self):
        self.contest.closes_at = timezone.now() - timedelta(minutes=1)
        self.contest.save()
        self.verify(self.voter)
        self.assertEqual(self.cast(self.alice).status_code, 403)
        self.assertEqual(Vote.objects.count(), 0)

    def test_candidate_from_other_contest_rejected(self):
        other = Contest.objects.create(name='Other', description='d', organizer=self.org, max_contestants=1)
        foreign = Contestant.objects.create(user=self.org, contest=other, name='F')
        self.verify(self.voter)
        self.cast(foreign)
        self.assertEqual(Vote.objects.count(), 0)


class ResultsTests(VotingBase):
    def test_tally_is_correct(self):
        extra = CustomUser.objects.create_user('x@example.com', 'pw-12345', name='X')
        for user, cand in [(self.voter, self.alice), (self.voter2, self.alice), (extra, self.bob)]:
            Vote.objects.create(user=user, contest=self.contest, contestant=cand)
        tally = [(c.name, n) for c, n in self.contest.tally()]
        self.assertEqual(tally, [('Alice', 2), ('Bob', 1)])

    def test_results_hidden_before_close_from_voters(self):
        self.client.force_login(self.voter)
        resp = self.client.get(reverse('contest:results', args=[self.contest.id]))
        self.assertEqual(resp.status_code, 403)

    def test_results_visible_to_creator_before_close(self):
        Vote.objects.create(user=self.voter, contest=self.contest, contestant=self.alice)
        self.client.force_login(self.org)
        resp = self.client.get(reverse('contest:results', args=[self.contest.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['total'], 1)

    def test_results_visible_to_everyone_after_close(self):
        self.contest.closes_at = timezone.now() - timedelta(minutes=1)
        self.contest.save()
        Vote.objects.create(user=self.voter, contest=self.contest, contestant=self.alice)
        self.client.force_login(self.voter)
        resp = self.client.get(reverse('contest:results', args=[self.contest.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual([(c.name, n) for c, n in resp.context['rows']], [('Alice', 1), ('Bob', 0)])
