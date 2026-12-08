from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import CustomUser

from .utils import generate_code


# Create your models here.
class Contest(models.Model):
    name = models.CharField(_("name"), max_length=150, blank=False)
    description = models.TextField()
    organizer = models.ForeignKey(CustomUser, models.CASCADE)
    max_contestants = models.PositiveIntegerField()
    date = models.DateTimeField(default=timezone.now)
    contest_code = models.CharField(
        _("contest code"), max_length=12, default=generate_code
    )
    opens_at = models.DateTimeField(_("voting opens"), default=timezone.now)
    closes_at = models.DateTimeField(_("voting closes"), null=True, blank=True)

    def __str__(self):
        return str(self.name)

    def is_open(self, now=None):
        now = now or timezone.now()
        return self.opens_at <= now and (self.closes_at is None or now < self.closes_at)

    def is_closed(self, now=None):
        now = now or timezone.now()
        return self.closes_at is not None and now >= self.closes_at

    def tally(self):
        """List of (contestant, votes) sorted by votes descending."""
        from django.db.models import Count
        qs = self.contestant_set.annotate(votes=Count('vote')).order_by('-votes', 'name')
        return [(c, c.votes) for c in qs]


class Contestant(models.Model):
    user = models.ForeignKey(CustomUser, models.CASCADE)
    contest = models.ForeignKey(Contest, models.CASCADE)
    name = models.CharField(_("name"), max_length=150, blank=False)
    manifesto = models.TextField(null=True, blank=True)

    def __str__(self):
        return str(self.user.name) + ' ' + str(self.contest.name)


class Vote(models.Model):
    """One ballot. The database allows at most one vote per user per contest."""
    user = models.ForeignKey(CustomUser, models.CASCADE)
    contest = models.ForeignKey(Contest, models.CASCADE)
    contestant = models.ForeignKey(Contestant, models.CASCADE)
    cast_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'contest'], name='one_vote_per_user_per_contest'),
        ]

    def __str__(self):
        return f'{self.user_id} -> {self.contestant_id} in {self.contest_id}'


class UsedPassNonce(models.Model):
    """Nonces of voting passes already presented; a pass works once."""
    nonce = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(CustomUser, models.CASCADE)
    contest = models.ForeignKey(Contest, models.CASCADE)
    used_at = models.DateTimeField(default=timezone.now)
