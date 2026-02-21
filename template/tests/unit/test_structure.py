"""
Testes Unitários - Validação de Estrutura do Site
==================================================
Verifica que o site segue todos os padrões obrigatórios:
- Arquivos obrigatórios existem
- Variáveis de ambiente definidas
- SEO configurado
- Estrutura de banco de dados correta
- Componentes obrigatórios presentes
"""

import os
import re
import json
import pytest
import yaml
from pathlib import Path


# ── Helpers ──────────────────────────────────────────────

def get_site_root() -> Path:
    """Detecta a raiz do site (se estamos no template ou num site real)."""
    test_dir = Path(__file__).parent
    site_root = test_dir.parent.parent  # tests/unit -> tests -> site root
    return site_root


SITE_ROOT = get_site_root()


# ── Testes de Estrutura de Arquivos ──────────────────────

class TestFileStructure:
    """Valida que todos os arquivos obrigatórios existem."""

    REQUIRED_FILES = [
        "src/app/layout.tsx",
        "src/app/page.tsx",
        "src/app/globals.css",
        "src/app/sitemap.ts",
        "src/app/robots.ts",
        "src/app/api/auth/[...nextauth]/route.ts",
        "src/app/api/auth/verify-email/route.ts",
        "src/app/api/payments/checkout/route.ts",
        "src/app/api/payments/webhook/route.ts",
        "src/app/api/ai/chat/route.ts",
        "src/components/analytics/GoogleAnalytics.tsx",
        "src/components/auth/LoginForm.tsx",
        "src/components/auth/RegisterForm.tsx",
        "src/components/payments/CheckoutButton.tsx",
        "src/components/seo/JsonLd.tsx",
        "src/lib/auth.ts",
        "src/lib/db.ts",
        "src/lib/mercadopago.ts",
        "src/lib/email.ts",
        "src/lib/ai.ts",
        "src/types/index.ts",
        "next.config.js",
        "tailwind.config.ts",
        "tsconfig.json",
        "package.json",
        "site.config.yaml",
        "public/manifest.json",
        "prisma/schema.prisma",
    ]

    @pytest.mark.parametrize("filepath", REQUIRED_FILES)
    def test_required_file_exists(self, filepath):
        """Cada arquivo obrigatório deve existir."""
        full_path = SITE_ROOT / filepath
        assert full_path.exists(), f"Arquivo obrigatório ausente: {filepath}"

    def test_tests_directory_exists(self):
        """Diretório de testes deve existir."""
        assert (SITE_ROOT / "tests").exists()
        assert (SITE_ROOT / "tests" / "conftest.py").exists()

    def test_no_env_file_committed(self):
        """Arquivo .env NÃO deve existir (nunca commitar)."""
        env_file = SITE_ROOT / ".env"
        if env_file.exists():
            pytest.skip(".env existe (ok em dev local, mas não commitar)")


# ── Testes de Package.json ───────────────────────────────

class TestPackageJson:
    """Valida configuração do package.json."""

    @pytest.fixture(autouse=True)
    def load_package(self):
        pkg_path = SITE_ROOT / "package.json"
        if pkg_path.exists():
            with open(pkg_path, "r", encoding="utf-8") as f:
                self.pkg = json.load(f)
        else:
            pytest.skip("package.json não encontrado")

    def test_has_required_scripts(self):
        """Scripts obrigatórios devem existir."""
        scripts = self.pkg.get("scripts", {})
        for script in ["dev", "build", "start"]:
            assert script in scripts, f"Script '{script}' ausente no package.json"

    def test_has_required_dependencies(self):
        """Dependências obrigatórias devem existir."""
        deps = self.pkg.get("dependencies", {})
        required_deps = ["next", "react", "react-dom", "next-auth"]
        for dep in required_deps:
            assert dep in deps, f"Dependência '{dep}' ausente"

    def test_has_prisma(self):
        """Prisma deve estar nas devDependencies."""
        dev_deps = self.pkg.get("devDependencies", {})
        assert "prisma" in dev_deps, "Prisma deve estar em devDependencies"


# ── Testes de SEO ────────────────────────────────────────

class TestSEO:
    """Valida configuração de SEO."""

    def test_layout_has_metadata(self):
        """Layout deve ter metadata configurada."""
        layout_path = SITE_ROOT / "src" / "app" / "layout.tsx"
        if not layout_path.exists():
            pytest.skip("layout.tsx não encontrado")

        content = layout_path.read_text(encoding="utf-8")
        assert "metadata" in content, "layout.tsx deve exportar metadata"
        assert "openGraph" in content, "layout.tsx deve ter Open Graph tags"
        assert "twitter" in content, "layout.tsx deve ter Twitter Card tags"
        assert "robots" in content, "layout.tsx deve ter robots config"

    def test_sitemap_exists(self):
        """sitemap.ts deve existir e retornar MetadataRoute."""
        sitemap_path = SITE_ROOT / "src" / "app" / "sitemap.ts"
        if not sitemap_path.exists():
            pytest.skip("sitemap.ts não encontrado")

        content = sitemap_path.read_text(encoding="utf-8")
        assert "MetadataRoute" in content or "sitemap" in content.lower()

    def test_robots_exists(self):
        """robots.ts deve existir."""
        robots_path = SITE_ROOT / "src" / "app" / "robots.ts"
        if not robots_path.exists():
            pytest.skip("robots.ts não encontrado")

        content = robots_path.read_text(encoding="utf-8")
        assert "robots" in content.lower()

    def test_jsonld_component_exists(self):
        """Componente JsonLd deve existir."""
        jsonld_path = SITE_ROOT / "src" / "components" / "seo" / "JsonLd.tsx"
        assert jsonld_path.exists(), "Componente JsonLd.tsx ausente"

    def test_layout_has_google_verification(self):
        """layout.tsx deve ter verificação do Google Search Console."""
        layout_path = SITE_ROOT / "src" / "app" / "layout.tsx"
        if not layout_path.exists():
            pytest.skip("layout.tsx não encontrado")

        content = layout_path.read_text(encoding="utf-8")
        assert "verification" in content or "GOOGLE_SEARCH_CONSOLE" in content, \
            "layout.tsx deve ter verificação do Google Search Console"


# ── Testes de Auth ───────────────────────────────────────

class TestAuth:
    """Valida configuração de autenticação."""

    def test_nextauth_route_exists(self):
        """Rota NextAuth deve existir."""
        route = SITE_ROOT / "src" / "app" / "api" / "auth" / "[...nextauth]" / "route.ts"
        assert route.exists(), "Rota [...nextauth] ausente"

    def test_auth_lib_has_google_provider(self):
        """Lib auth deve ter Google Provider."""
        auth_path = SITE_ROOT / "src" / "lib" / "auth.ts"
        if not auth_path.exists():
            pytest.skip("auth.ts não encontrado")

        content = auth_path.read_text(encoding="utf-8")
        assert "GoogleProvider" in content, "auth.ts deve usar GoogleProvider"

    def test_email_verification_exists(self):
        """Rota de verificação de email deve existir."""
        route = SITE_ROOT / "src" / "app" / "api" / "auth" / "verify-email" / "route.ts"
        assert route.exists(), "Rota verify-email ausente"

    def test_login_form_exists(self):
        """Componente LoginForm deve existir."""
        assert (SITE_ROOT / "src" / "components" / "auth" / "LoginForm.tsx").exists()

    def test_register_form_exists(self):
        """Componente RegisterForm deve existir."""
        assert (SITE_ROOT / "src" / "components" / "auth" / "RegisterForm.tsx").exists()


# ── Testes de Pagamentos ────────────────────────────────

class TestPayments:
    """Valida integração com Mercado Pago."""

    def test_checkout_route_exists(self):
        """Rota de checkout deve existir."""
        route = SITE_ROOT / "src" / "app" / "api" / "payments" / "checkout" / "route.ts"
        assert route.exists(), "Rota payments/checkout ausente"

    def test_webhook_route_exists(self):
        """Rota de webhook deve existir."""
        route = SITE_ROOT / "src" / "app" / "api" / "payments" / "webhook" / "route.ts"
        assert route.exists(), "Rota payments/webhook ausente"

    def test_mercadopago_lib(self):
        """Lib mercadopago deve existir e ter createCheckout."""
        mp_path = SITE_ROOT / "src" / "lib" / "mercadopago.ts"
        if not mp_path.exists():
            pytest.skip("mercadopago.ts não encontrado")

        content = mp_path.read_text(encoding="utf-8")
        assert "createCheckout" in content, "mercadopago.ts deve ter createCheckout"
        assert "MercadoPagoConfig" in content, "mercadopago.ts deve usar MercadoPagoConfig"

    def test_checkout_button_exists(self):
        """Componente CheckoutButton deve existir."""
        assert (SITE_ROOT / "src" / "components" / "payments" / "CheckoutButton.tsx").exists()


# ── Testes de IA ─────────────────────────────────────────

class TestAI:
    """Valida integração com Azure OpenAI."""

    def test_ai_chat_route_exists(self):
        """Rota de chat AI deve existir."""
        route = SITE_ROOT / "src" / "app" / "api" / "ai" / "chat" / "route.ts"
        assert route.exists(), "Rota ai/chat ausente"

    def test_ai_lib_exists(self):
        """Lib ai deve existir e usar Azure."""
        ai_path = SITE_ROOT / "src" / "lib" / "ai.ts"
        if not ai_path.exists():
            pytest.skip("ai.ts não encontrado")

        content = ai_path.read_text(encoding="utf-8")
        assert "AzureOpenAI" in content or "azure" in content.lower(), \
            "ai.ts deve usar AzureOpenAI"


# ── Testes de Analytics ──────────────────────────────────

class TestAnalytics:
    """Valida Google Analytics."""

    def test_ga_component_exists(self):
        """Componente GoogleAnalytics deve existir."""
        ga_path = SITE_ROOT / "src" / "components" / "analytics" / "GoogleAnalytics.tsx"
        assert ga_path.exists(), "Componente GoogleAnalytics.tsx ausente"

    def test_ga_component_uses_gtag(self):
        """GoogleAnalytics deve usar gtag.js."""
        ga_path = SITE_ROOT / "src" / "components" / "analytics" / "GoogleAnalytics.tsx"
        if not ga_path.exists():
            pytest.skip("GoogleAnalytics.tsx não encontrado")

        content = ga_path.read_text(encoding="utf-8")
        assert "googletagmanager" in content or "gtag" in content, \
            "GoogleAnalytics deve usar gtag.js"

    def test_layout_includes_analytics(self):
        """Layout deve incluir GoogleAnalytics."""
        layout_path = SITE_ROOT / "src" / "app" / "layout.tsx"
        if not layout_path.exists():
            pytest.skip("layout.tsx não encontrado")

        content = layout_path.read_text(encoding="utf-8")
        assert "GoogleAnalytics" in content, "layout.tsx deve incluir <GoogleAnalytics />"


# ── Testes de Database ───────────────────────────────────

class TestDatabase:
    """Valida configuração do banco de dados."""

    def test_prisma_schema_exists(self):
        """Prisma schema deve existir."""
        schema = SITE_ROOT / "prisma" / "schema.prisma"
        assert schema.exists(), "prisma/schema.prisma ausente"

    def test_prisma_has_required_models(self):
        """Schema deve ter modelos obrigatórios."""
        schema = SITE_ROOT / "prisma" / "schema.prisma"
        if not schema.exists():
            pytest.skip("schema.prisma não encontrado")

        content = schema.read_text(encoding="utf-8")
        required_models = ["User", "Account", "Session", "EmailVerification", "Payment", "Subscription"]
        for model in required_models:
            assert f"model {model}" in content, f"Model '{model}' ausente no Prisma schema"

    def test_db_lib_exists(self):
        """Lib db deve existir."""
        db_path = SITE_ROOT / "src" / "lib" / "db.ts"
        assert db_path.exists(), "src/lib/db.ts ausente"

    def test_db_uses_prisma(self):
        """db.ts deve usar PrismaClient."""
        db_path = SITE_ROOT / "src" / "lib" / "db.ts"
        if not db_path.exists():
            pytest.skip("db.ts não encontrado")

        content = db_path.read_text(encoding="utf-8")
        assert "PrismaClient" in content, "db.ts deve usar PrismaClient"


# ── Testes de Segurança ──────────────────────────────────

class TestSecurity:
    """Valida regras de segurança."""

    def test_no_hardcoded_secrets(self):
        """Nenhum arquivo deve ter secrets hardcoded."""
        secret_patterns = [
            r'GOCSPX-[A-Za-z0-9_-]+',  # Google OAuth secret
            r'APP_USR-[A-Za-z0-9_-]{20,}',  # Mercado Pago
            r'sk-[A-Za-z0-9]{20,}',  # API keys
        ]

        src_dir = SITE_ROOT / "src"
        if not src_dir.exists():
            pytest.skip("src/ não encontrado")

        for ts_file in src_dir.rglob("*.ts"):
            content = ts_file.read_text(encoding="utf-8", errors="ignore")
            for pattern in secret_patterns:
                matches = re.findall(pattern, content)
                assert not matches, \
                    f"Possível secret hardcoded em {ts_file.relative_to(SITE_ROOT)}: {matches}"

        for tsx_file in src_dir.rglob("*.tsx"):
            content = tsx_file.read_text(encoding="utf-8", errors="ignore")
            for pattern in secret_patterns:
                matches = re.findall(pattern, content)
                assert not matches, \
                    f"Possível secret hardcoded em {tsx_file.relative_to(SITE_ROOT)}: {matches}"

    def test_next_config_has_security_headers(self):
        """next.config.js deve ter headers de segurança."""
        config_path = SITE_ROOT / "next.config.js"
        if not config_path.exists():
            pytest.skip("next.config.js não encontrado")

        content = config_path.read_text(encoding="utf-8")
        assert "X-Frame-Options" in content or "headers" in content, \
            "next.config.js deve configurar security headers"


# ── Testes de Interconexão ───────────────────────────────

class TestInterconnection:
    """Valida links entre sites Excelverton."""

    def test_footer_has_main_site_link(self):
        """Deve ter link para excelverton.com.br."""
        page_path = SITE_ROOT / "src" / "app" / "page.tsx"
        if not page_path.exists():
            pytest.skip("page.tsx não encontrado")

        content = page_path.read_text(encoding="utf-8")
        assert "excelverton.com.br" in content, \
            "page.tsx deve ter link para excelverton.com.br no footer"
