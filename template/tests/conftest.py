"""
Conftest - Configuração global de testes
==========================================
Fixtures compartilhados entre testes unitários e E2E.
"""

import os
import sys
import pytest
import yaml
from pathlib import Path


def get_project_root() -> Path:
    """Retorna a raiz do projeto criador-sites."""
    return Path(__file__).parent.parent.parent


def get_site_path(site_name: str = None) -> Path:
    """Retorna o caminho de um site específico ou do template."""
    root = get_project_root()
    if site_name:
        return root / "sites" / site_name
    return root / "template"


@pytest.fixture
def project_root():
    """Fixture: raiz do projeto."""
    return get_project_root()


@pytest.fixture
def template_path():
    """Fixture: caminho do template."""
    return get_project_root() / "template"


@pytest.fixture
def site_path(request):
    """Fixture: caminho de um site (usa marker @pytest.mark.site('nome'))."""
    marker = request.node.get_closest_marker("site")
    if marker:
        return get_site_path(marker.args[0])
    return get_site_path()


@pytest.fixture
def standards():
    """Fixture: carrega as regras de padrão do standards.yaml."""
    root = get_project_root()
    standards_file = root / "config" / "standards.yaml"
    with open(standards_file, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@pytest.fixture
def site_config(site_path):
    """Fixture: carrega site.config.yaml de um site."""
    config_file = site_path / "site.config.yaml"
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return None


@pytest.fixture
def env_template():
    """Fixture: carrega .env.template."""
    root = get_project_root()
    env_file = root / "config" / ".env.template"
    with open(env_file, "r", encoding="utf-8") as f:
        content = f.read()

    # Extrair nomes de variáveis
    vars = []
    for line in content.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            var_name = line.split("=")[0].strip()
            vars.append(var_name)
    return vars
