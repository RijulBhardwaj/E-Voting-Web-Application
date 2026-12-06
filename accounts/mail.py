from django.core.mail import EmailMessage
from django.template import loader


def send_confirm_mail(user, email):

    mail_subject = 'Activate your VoteNow account'
    context = {'user':user}
    message = loader.get_template('accounts/email.html').render(context)
    to_email = email
    from_email = 'noreply@votenow.xyz'
    msg = EmailMessage(mail_subject, message, to=[to_email],from_email=from_email)
    msg.content_subtype = 'html'
    msg.send()
