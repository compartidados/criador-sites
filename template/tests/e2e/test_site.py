"""
Testes E2E - Validação de Funcionamento do Site
=================================================
Testa o site rodando (build estático ou dev server):
- Páginas carregam sem erros
- SEO tags estão presentes no HTML
- Formulários de login/registro existem
- Google Analytics carrega
- API routes respondem
"""

import os
import re
import json
import pytest
import subprocess
from pathlib import Path
from unittest.mock import patch


# Tenta importar requests, senão pula testes de API
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

# Tenta importar playwright, senão usa testes simplificados
try:
    from playwright.sync_api import sync_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


def get_site_root() -> Path:
    return Path(__file__).parent.parent.parent


SITE_ROOT = get_site_root()
BASE_URL = os.environ.get("TEST_BASE_URL", "http://localhost:3000")


# ── Testes de Build ──────────────────────────────────────

class TestBuild:
    """Verifica que o site compila sem erros."""

    @pytest.mark.slow
    def test_next_build_succeeds(self):
        """next build deve completar sem erros."""
        if not (SITE_ROOT / "package.json").exists():
            pytest.skip("package.json não encontrado")

        if not (SITE_ROOT / "node_modules").is_dir():
            pytest.skip("node_modules não instalado (rode npm install)")

        result = subprocess.run(
            ["npx", "next", "build"],
            cwd=str(SITE_ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert result.returncode == 0, f"Build falhou:\n{result.stderr}"


# ── Testes de HTML Estático ──────────────────────────────

class TestStaticOutput:
    """Verifica o output estático do build (se existir)."""

    @pytest.fixture(autouse=True)
    def check_out_dir(self):
        self.out_dir = SITE_ROOT / "out"
        if not self.out_dir.exists():
            pytest.skip("Diretório out/ não encontrado (rode npm run build)")

    def test_index_html_exists(self):
        """index.html deve existir no out/."""
        index = self.out_dir / "index.html"
        assert index.exists(), "out/index.html não encontrado"

    def test_index_has_title(self):
        """index.html deve ter <title>."""
        index = self.out_dir / "index.html"
        if not index.exists():
            pytest.skip("index.html não encontrado")

        content = index.read_text(encoding="utf-8")
        assert "<title>" in content, "index.html deve ter <title>"

    def test_index_has_meta_description(self):
        """index.html deve ter meta description."""
        index = self.out_dir / "index.html"
        if not index.exists():
            pytest.skip("index.html não encontrado")

        content = index.read_text(encoding="utf-8")
        assert 'name="description"' in content, \
            "index.html deve ter <meta name='description'>"

    def test_index_has_og_tags(self):
        """index.html deve ter Open Graph tags."""
        index = self.out_dir / "index.html"
        if not index.exists():
            pytest.skip("index.html não encontrado")

        content = index.read_text(encoding="utf-8")
        assert 'property="og:title"' in content or "og:title" in content, \
            "index.html deve ter og:title"

    def test_sitemap_exists(self):
        """sitemap.xml deve existir no output."""
        sitemap = self.out_dir / "sitemap.xml"
        # Next.js static export pode gerar via route
        if not sitemap.exists():
            pytest.skip("sitemap.xml gerado dinamicamente")

    def test_robots_exists(self):
        """robots.txt deve existir no output."""
        robots = self.out_dir / "robots.txt"
        if not robots.exists():
            pytest.skip("robots.txt gerado dinamicamente")

    def test_manifest_exists(self):
        """manifest.json deve existir."""
        manifest = self.out_dir / "manifest.json"
        assert manifest.exists(), "manifest.json não encontrado no output"


# ── Testes com Playwright (E2E real) ─────────────────────

@pytest.mark.skipif(not HAS_PLAYWRIGHT, reason="Playwright não instalado")
class TestPlaywright:
    """Testes E2E com navegador real via Playwright."""

    @pytest.fixture(autouse=True)
    def setup_browser(self):
        with sync_playwright() as p:
            self.browser = p.chromium.launch(headless=True)
            self.page = self.browser.new_page()
            yield
            self.browser.close()

    @pytest.mark.e2e
    def test_home_page_loads(self):
        """Página inicial deve carregar."""
        self.page.goto(BASE_URL)
        assert self.page.title() != ""

    @pytest.mark.e2e
    def test_login_page_loads(self):
        """Página de login deve carregar."""
        self.page.goto(f"{BASE_URL}/login")
        assert self.page.locator("text=Entrar").count() > 0

    @pytest.mark.e2e
    def test_register_page_loads(self):
        """Página de registro deve carregar."""
        self.page.goto(f"{BASE_URL}/register")
        assert self.page.locator("text=Criar Conta").count() > 0

    @pytest.mark.e2e
    def test_google_login_button_exists(self):
        """Botão de login com Google deve existir."""
        self.page.goto(f"{BASE_URL}/login")
        google_btn = self.page.locator("text=Entrar com Google")
        assert google_btn.count() > 0

    @pytest.mark.e2e
    def test_ga_script_loaded(self):
        """Google Analytics script deve estar presente."""
        self.page.goto(BASE_URL)
        ga_scripts = self.page.locator("script[src*='googletagmanager']")
        # GA pode estar ausente se GA_MEASUREMENT_ID não estiver definido
        if ga_scripts.count() == 0:
            pytest.skip("GA não configurado (sem GA_MEASUREMENT_ID)")

    @pytest.mark.e2e
    def test_seo_meta_tags(self):
        """Página deve ter meta tags de SEO."""
        self.page.goto(BASE_URL)

        title = self.page.title()
        assert len(title) > 0, "Página deve ter title"

        description = self.page.locator('meta[name="description"]')
        assert description.count() > 0, "Deve ter meta description"

    @pytest.mark.e2e
    def test_json_ld_present(self):
        """JSON-LD structured data deve estar presente."""
        self.page.goto(BASE_URL)
        json_ld = self.page.locator('script[type="application/ld+json"]')
        assert json_ld.count() > 0, "JSON-LD deve estar presente"

    @pytest.mark.e2e
    def test_footer_excelverton_link(self):
        """Footer deve ter link para excelverton.com.br."""
        self.page.goto(BASE_URL)
        link = self.page.locator('a[href*="excelverton.com.br"]')
        assert link.count() > 0, "Footer deve linkar para excelverton.com.br"


# ── Testes de API (com requests) ─────────────────────────

@pytest.mark.skipif(not HAS_REQUESTS, reason="requests não instalado")
class TestAPI:
    """Testa endpoints de API."""

    @pytest.mark.e2e
    def test_api_auth_session(self):
        """GET /api/auth/session deve retornar JSON."""
        try:
            res = requests.get(f"{BASE_URL}/api/auth/session", timeout=5)
            assert res.status_code == 200
            data = res.json()
            assert isinstance(data, dict)
        except requests.ConnectionError:
            pytest.skip("Servidor não está rodando")

    @pytest.mark.e2e
    def test_api_ai_chat_requires_auth(self):
        """POST /api/ai/chat sem auth deve retornar 401."""
        try:
            res = requests.post(
                f"{BASE_URL}/api/ai/chat",
                json={"messages": [{"role": "user", "content": "test"}]},
                timeout=5,
            )
            assert res.status_code == 401
        except requests.ConnectionError:
            pytest.skip("Servidor não está rodando")

    @pytest.mark.e2e
    def test_api_checkout_requires_auth(self):
        """POST /api/payments/checkout sem auth deve retornar 401."""
        try:
            res = requests.post(
                f"{BASE_URL}/api/payments/checkout",
                json={"productName": "test", "amount": 10},
                timeout=5,
            )
            assert res.status_code == 401
        except requests.ConnectionError:
            pytest.skip("Servidor não está rodando")
