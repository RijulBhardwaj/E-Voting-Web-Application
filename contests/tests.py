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


class QrTests(TestCase):
    """The QR code encodes base64(email); verify decodes it from an uploaded image."""

    def test_encode_decode_roundtrip(self):
        from accounts.utils import decode_data, encode_data
        self.assertEqual(decode_data(encode_data('a@example.com')), 'a@example.com')

    def test_verify_decodes_uploaded_qr_image(self):
        import io

        import qrcode
        from django.core.files.uploadedfile import SimpleUploadedFile

        from accounts.utils import encode_data
        buf = io.BytesIO()
        qrcode.make(encode_data('a@example.com')).save(buf, 'PNG')
        upload = SimpleUploadedFile('qr.png', buf.getvalue(), content_type='image/png')
        resp = self.client.post(reverse('contest:verify'), {'qrcode': upload})
        self.assertRedirects(resp, reverse('contest:home'))

    def test_verify_without_file_rerenders_form(self):
        resp = self.client.post(reverse('contest:verify'), {})
        self.assertEqual(resp.status_code, 200)


class JoinContestEdgeTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user('o@example.com', 'pw-12345', name='Org')
        self.client.force_login(self.user)

    def test_unknown_contest_code_is_handled(self):
        resp = self.client.post(reverse('contest:join-contest'),
                                {'contest_code': 'nope', 'manifesto': 'x'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Contestant.objects.count(), 0)

    def test_dashboard_is_private_to_owner(self):
        other = CustomUser.objects.create_user('p@example.com', 'pw-12345', name='P')
        resp = self.client.get(reverse('account:dashboard', args=[other.id]))
        self.assertRedirects(resp, reverse('contest:home'))
