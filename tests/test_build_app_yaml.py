import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "build_app_yaml.py"

EXAMPLE = """runtime: python312

env_variables:
  # Flask
  FLASK_SECRET_KEY: "REPLACE_WITH_SECURE_RANDOM_KEY"

  STRIPE_SECRET_KEY: "REPLACE_WITH_STRIPE_KEY"

# ==========
# SCALING
# ==========

automatic_scaling:
  min_instances: 1
"""


@pytest.fixture(scope="module")
def builder():
    spec = importlib.util.spec_from_file_location("build_app_yaml", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_render_replaces_only_the_env_block(builder):
    out = builder.render(EXAMPLE, {"FLASK_SECRET_KEY": 'a"b', "ADMIN_API_KEY": "k"})
    assert out == (
        "runtime: python312\n\n"
        "env_variables:\n"
        '  ADMIN_API_KEY: "k"\n'
        '  FLASK_SECRET_KEY: "a\\"b"\n'
        "\n"
        "# ==========\n# SCALING\n# ==========\n\n"
        "automatic_scaling:\n  min_instances: 1\n"
    )


def test_render_handles_crlf_examples(builder):
    out = builder.render(EXAMPLE.replace("\n", "\r\n"), {"ADMIN_API_KEY": "k"})
    assert "REPLACE_WITH" not in out
    assert "automatic_scaling:" in out


def test_check_rejects_a_placeholder_secret(builder):
    with pytest.raises(SystemExit):
        builder.check({"FLASK_SECRET_KEY": "REPLACE_WITH_SECURE_RANDOM_KEY"})


def test_check_allows_unconfigured_stripe(builder):
    builder.check({"STRIPE_SECRET_KEY": "REPLACE_WITH_STRIPE_KEY", "ADMIN_API_KEY": "k"})
