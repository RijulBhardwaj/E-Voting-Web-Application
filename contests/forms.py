from django import forms
from django.forms.widgets import TextInput

from .models import *


class UploadQrcodeForm(forms.Form):
    qrcode = forms.FileField()

class CreateContestForm(forms.ModelForm):
    name = forms.CharField(max_length=100, widget=TextInput(attrs={'class':'form-control', 'placeholder':'Enter title of Contest', 'required':'required'}))
    description = forms.CharField(widget=forms.Textarea(attrs={'class':'form-control', 'placeholder':'Simple Description of contest', 'required':'required'}))
    max_contestants = forms.IntegerField(widget=forms.NumberInput(attrs={'class':'form-control', 'type':'number', 'placeholder':'Number of contestant in your contest', 'required':'required'}))

    opens_at = forms.DateTimeField(required=False, label='Voting opens (optional, default now)',
                                   widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}))
    closes_at = forms.DateTimeField(required=False, label='Voting closes (optional)',
                                    widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}))

    def clean(self):
        data = super().clean()
        opens, closes = data.get('opens_at'), data.get('closes_at')
        if opens and closes and closes <= opens:
            raise forms.ValidationError('Closing time must be after opening time.')
        return data

    def save(self, commit=True):
        obj = super().save(commit=False)
        if not self.cleaned_data.get('opens_at'):
            from django.utils import timezone
            obj.opens_at = timezone.now()
        if commit:
            obj.save()
        return obj

    class Meta:
        model = Contest
        fields = ['name', 'description', 'max_contestants', 'opens_at', 'closes_at']

class JoinContestForm(forms.Form):
    contest_code = forms.CharField(max_length=12, widget=TextInput(attrs={'class':'form-control', 'placeholder':'Contest Code', 'required':'required'}))
    manifesto = forms.CharField(widget=forms.Textarea(attrs={'class':'form-control', 'placeholder':'Why should people vote you?', 'required':'required'}))


class VoteForm(forms.Form):
    contestant = forms.ModelChoiceField(queryset=Contestant.objects.none(), empty_label=None,
                                        widget=forms.RadioSelect)

    def __init__(self, contest, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['contestant'].queryset = contest.contestant_set.all()
