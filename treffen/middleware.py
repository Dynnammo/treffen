from django.conf import settings
from django.urls import Resolver404, resolve
from django.utils import translation

from .models import Game


class GameLocaleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        game = self.get_game(request)
        if game is None or game.locale not in dict(settings.LANGUAGES):
            return self.get_response(request)
        with translation.override(game.locale):
            request.LANGUAGE_CODE = game.locale
            response = self.get_response(request)
            response.headers.setdefault('Content-Language', game.locale)
            return response

    def get_game(self, request):
        game_id = request.COOKIES.get('game_id')
        if game_id:
            try:
                game = Game.objects.filter(pk=game_id).first()
            except (TypeError, ValueError):
                game = None
            if game is not None:
                return game

        game_name = request.POST.get('game_name')
        if not game_name:
            try:
                game_name = resolve(request.path_info).kwargs.get('game_name')
            except Resolver404:
                return None
        if game_name:
            return Game.objects.filter(name=game_name).first()
        return None
