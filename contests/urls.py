from django.urls import path

from . import views

app_name='contest'
urlpatterns = [
    path("", views.home, name="home"),
    path('verify/', views.verify, name='verify'),
    path('verify/<int:contest_id>/', views.verify, name='verify-contest'),
    path('contests/', views.contest_list, name='list'),
    path('ticket/<int:contest_id>/', views.ticket, name='ticket'),
    path('vote/<int:contest_id>/', views.vote, name='vote'),
    path('results/<int:contest_id>/', views.results, name='results'),
    path('create_contest/', views.contest, name='create-contest'),
    path('join_contest/', views.join_contest, name='join-contest')
]
