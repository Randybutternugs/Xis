import pytest


@pytest.fixture
def construction(app):
    """Turn the under-construction gate on for one test."""
    app.config['UNDER_CONSTRUCTION'] = True
    yield
    app.config['UNDER_CONSTRUCTION'] = False


@pytest.mark.parametrize('path', ['/', '/about', '/sell', '/contact'])
def test_public_pages_show_placeholder(client, construction, path):
    resp = client.get(path)
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert 'Under Construction' in body
    assert 'Tulllogo.svg' in body


def test_contact_post_is_blocked(client, construction):
    resp = client.post('/contact', data={'feedbackemail': 'a@b.com'})
    assert resp.status_code == 200
    assert 'Under Construction' in resp.get_data(as_text=True)


def test_login_still_works(client, construction):
    resp = client.get('/login')
    assert resp.status_code == 200
    assert 'Under Construction' not in resp.get_data(as_text=True)


def test_gate_off_shows_real_home(client):
    resp = client.get('/')
    assert resp.status_code == 200
    assert 'Under Construction' not in resp.get_data(as_text=True)


def test_flag_defaults_on(monkeypatch):
    monkeypatch.delenv('UNDER_CONSTRUCTION', raising=False)
    from xissite import create_app
    assert create_app().config['UNDER_CONSTRUCTION'] is True
