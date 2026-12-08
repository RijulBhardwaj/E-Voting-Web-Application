from django.contrib import admin

from .models import Contest, Contestant, Vote


@admin.register(Contest)
class ContestAdmin(admin.ModelAdmin):
    list_display = ('name', 'organizer', 'opens_at', 'closes_at')


@admin.register(Contestant)
class ContestantAdmin(admin.ModelAdmin):
    list_display = ('name', 'contest')


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('contest', 'contestant', 'user', 'cast_at')
    list_filter = ('contest',)
