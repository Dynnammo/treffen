from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Player, Game


class RegistrationForm(forms.ModelForm):
    game_name = forms.CharField(
        max_length=Game.name.field.max_length,
        label=_('Game name'),
        required=True
    )

    class Meta:
        model = Player
        fields = ("name", "picture",)

    def is_valid(self):
        valid = super(RegistrationForm, self).is_valid()
        cleaned_data = self.cleaned_data
        if not cleaned_data.get('picture') and not cleaned_data.get('name'):
            self.add_error(None, _('Name or picture must be given'))
            return False
        game_name = cleaned_data.get('game_name')
        if game_name and not Game.objects.filter(name=game_name).exists():
            self.add_error(
                'game_name',
                _('Game does not exist: please check game name')
            )
            return False
        return valid


class ZielValidationForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ('player_code',)
