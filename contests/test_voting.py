import io
from datetime import timedelta

import qrcode
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.signing import TimestampSigner
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser

from .models import Contest, Contestant, UsedPassNonce, Vote
from .tokens import issue_pass


def qr_upload(text):
    buf = io.BytesIO()
    qrcode.make(text).save(buf, 'PNG')
    return SimpleUploadedFile('qr.png', buf.getvalue(), content_type='image/png')


class VotingBase(TestCase):
    def setUp(self):
        cache.clear()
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
                                {'qrcode': qr_upload(issue_pass(user, contest))})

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
                         {'qrcode': qr_upload(issue_pass(self.org, self.contest))})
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


class PassTokenTests(VotingBase):
    def upload(self, text, contest=None):
        self.client.force_login(self.voter)
        contest = contest or self.contest
        return self.client.post(reverse('contest:verify-contest', args=[contest.id]),
                                {'qrcode': qr_upload(text)}, follow=True)

    def assertRejected(self, resp):
        self.assertNotIn('qr_verified', self.client.session)
        self.assertEqual(resp.status_code, 200)
        return [str(m) for m in resp.context['messages']]

    def test_valid_pass_accepted_and_nonce_stored(self):
        self.upload(issue_pass(self.voter, self.contest))
        self.assertIn(str(self.contest.id), self.client.session['qr_verified'])
        self.assertEqual(UsedPassNonce.objects.count(), 1)

    def test_bad_signature_rejected(self):
        token = issue_pass(self.voter, self.contest)
        msgs = self.assertRejected(self.upload(token[:-2] + ('AA' if token[-2:] != 'AA' else 'BB')))
        self.assertTrue(any('not a valid' in m for m in msgs))

    def test_forged_old_style_email_qr_rejected(self):
        from accounts.utils import encode_data
        self.assertRejected(self.upload(encode_data(self.voter.email)))

    def test_token_signed_with_other_salt_rejected(self):
        self.assertRejected(self.upload(TimestampSigner(salt='x').sign_object({'u': self.voter.id, 'c': self.contest.id, 'n': 'a'})))

    @override_settings(VOTE_PASS_MAX_AGE=-1)
    def test_expired_pass_rejected(self):
        msgs = self.assertRejected(self.upload(issue_pass(self.voter, self.contest)))
        self.assertTrue(any('expired' in m for m in msgs))

    def test_pass_of_other_user_rejected(self):
        msgs = self.assertRejected(self.upload(issue_pass(self.voter2, self.contest)))
        self.assertTrue(any('another account' in m for m in msgs))

    def test_pass_for_other_contest_rejected(self):
        other = Contest.objects.create(name='O', description='d', organizer=self.org, max_contestants=1)
        msgs = self.assertRejected(self.upload(issue_pass(self.voter, other)))
        self.assertTrue(any('different contest' in m for m in msgs))

    def test_reused_nonce_rejected(self):
        token = issue_pass(self.voter, self.contest)
        self.upload(token)
        self.client.logout()
        msgs = self.assertRejected(self.upload(token))
        self.assertTrue(any('already used' in m for m in msgs))

    def test_ticket_page_issues_qr(self):
        self.client.force_login(self.voter)
        resp = self.client.get(reverse('contest:ticket', args=[self.contest.id]))
        self.assertContains(resp, 'data:image/png;base64,')


class ListAndRateLimitTests(VotingBase):
    def test_listing_groups_contests(self):
        now = timezone.now()
        Contest.objects.create(name='Soon', description='d', organizer=self.org, max_contestants=1,
                               opens_at=now + timedelta(days=1))
        done = Contest.objects.create(name='Done', description='d', organizer=self.org, max_contestants=1,
                                      opens_at=now - timedelta(days=2), closes_at=now - timedelta(days=1))
        self.client.force_login(self.voter)
        resp = self.client.get(reverse('contest:list'))
        self.assertEqual([c.name for c in resp.context['open']], ['Rep'])
        self.assertEqual([c.name for c in resp.context['upcoming']], ['Soon'])
        self.assertEqual([c.name for c in resp.context['closed']], ['Done'])
        self.assertContains(resp, reverse('contest:results', args=[done.id]))
        self.assertContains(resp, reverse('contest:ticket', args=[self.contest.id]))

    @override_settings(RATE_LIMIT_MAX=3)
    def test_verify_is_rate_limited(self):
        self.client.force_login(self.voter)
        url = reverse('contest:verify-contest', args=[self.contest.id])
        codes = [self.client.post(url, {'qrcode': qr_upload('junk')}).status_code for _ in range(5)]
        self.assertEqual(codes[:3], [200] * 3)
        self.assertEqual(codes[3:], [429, 429])

    @override_settings(RATE_LIMIT_MAX=2)
    def test_vote_is_rate_limited(self):
        self.client.force_login(self.voter)
        url = reverse('contest:vote', args=[self.contest.id])
        codes = [self.client.post(url, {'contestant': self.alice.id}).status_code for _ in range(4)]
        self.assertEqual(codes[2:], [429, 429])
        self.assertEqual(Vote.objects.count(), 0)

    @override_settings(RATE_LIMIT_MAX=2)
    def test_get_requests_not_limited(self):
        self.client.force_login(self.voter)
        url = reverse('contest:verify-contest', args=[self.contest.id])
        self.assertTrue(all(self.client.get(url).status_code == 200 for _ in range(5)))
