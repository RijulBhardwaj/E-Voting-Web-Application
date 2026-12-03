import tempfile

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import CustomUser


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class RegistrationFlowTests(TestCase):
    def test_register_confirm_login(self):
        resp = self.client.post(reverse('account:register'), {
            'name': 'Ada', 'email': 'ada@example.com',
            'password': 'S3cure-pass!', 'password_': 'S3cure-pass!'})
        user = CustomUser.objects.get(email='ada@example.com')
        self.assertRedirects(resp, reverse('account:confirm', args=[user.id]))
        self.assertFalse(user.is_active)
        self.assertTrue(user.qr_code)
        self.assertEqual(len(mail.outbox), 1)

        resp = self.client.post(reverse('account:confirm', args=[user.id]),
                                {'confirmation_code': user.confirmation_code})
        self.assertRedirects(resp, reverse('account:login'))
        user.refresh_from_db()
        self.assertTrue(user.is_active and user.is_confirmed)

        resp = self.client.post(reverse('account:login'),
                                {'email': 'ada@example.com', 'password': 'S3cure-pass!'})
        self.assertRedirects(resp, reverse('account:dashboard', args=[user.id]))

    def test_wrong_confirmation_code_keeps_account_inactive(self):
        user = CustomUser.objects.create_user('b@example.com', 'x', name='B', is_active=False)
        self.client.post(reverse('account:confirm', args=[user.id]), {'confirmation_code': '1'})
        user.refresh_from_db()
        self.assertFalse(user.is_active)
