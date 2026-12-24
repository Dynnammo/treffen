from django import urls
from django.contrib.auth.models import User
import pytest

from factories import GameFactory, PlayerFactory

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_user():
    return User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='password'
    )


def test_game_locale_defaults_to_english():
    game = GameFactory.create()

    assert game.locale == 'en'


def test_game_locale_is_editable_in_admin(client, admin_user):
    game = GameFactory.create()
    client.force_login(admin_user)

    resp = client.get(
        urls.reverse('admin:treffen_game_change', args=[game.id])
    )

    assert resp.status_code == 200
    assert 'name="locale"' in resp.content.decode()


def test_waiting_page_uses_game_locale(client):
    game = GameFactory.create(locale='fr', name='Partie')
    player = PlayerFactory.create(game=game, name='Alice')
    client.cookies['player_id'] = player.id
    client.cookies['game_id'] = game.id

    resp = client.get(urls.reverse('waiting_page'))

    assert resp.status_code == 200
    assert resp['Content-Language'] == 'fr'
    assert (
        'Vous êtes le joueur Alice et vous êtes inscrit à la partie Partie'
        in resp.content.decode()
    )


def test_registration_errors_use_game_locale(client):
    game = GameFactory.create(locale='fr', name='Partie')

    resp = client.post(
        urls.reverse('registration'),
        {'game_name': game.name}
    )

    content = resp.content.decode()
    assert resp.status_code == 200
    assert resp['Content-Language'] == 'fr'
    assert 'Nom de la partie' in content
    assert 'Veuillez indiquer un nom ou une image' in content


def test_flash_messages_use_game_locale(ready_config):
    client, game, _ = ready_config
    game.locale = 'fr'
    game.status = game.STARTED
    game.save()

    resp = client.get(urls.reverse('waiting_page'))
    assert resp.status_code == 302

    resp = client.get(resp.url)

    assert resp.status_code == 200
    assert resp['Content-Language'] == 'fr'
    assert 'La partie vient de commencer !' in resp.content.decode()


def test_admin_dashboard_uses_game_locale(client, admin_user):
    game = GameFactory.create(locale='fr', name='Partie')
    client.force_login(admin_user)

    resp = client.get(
        urls.reverse('admin_game', kwargs={'game_name': game.name})
    )

    assert resp.status_code == 200
    assert resp['Content-Language'] == 'fr'
    assert 'Administration de la partie' in resp.content.decode()


def test_invalid_game_cookie_uses_default_locale(client):
    client.cookies['game_id'] = 'not-a-primary-key'

    resp = client.get(urls.reverse('registration'))

    assert resp.status_code == 200
    assert resp['Content-Language'] == 'en'


def test_unknown_url_uses_default_locale(client):
    resp = client.get('/does-not-exist')

    assert resp.status_code == 404
    assert resp['Content-Language'] == 'en'
