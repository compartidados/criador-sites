"""
Azure Function: Validação de Estrutura do Site
================================================
Recebe a estrutura de um site via POST e valida se todos os
arquivos obrigatórios, variáveis de ambiente e padrões SEO
estão sendo seguidos conforme o standards.yaml.

Retorna um relatório detalhado de conformidade.
"""

import azure.functions as func
import json
import logging
from typing import Any

# Arquivos obrigatórios que todo site deve ter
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
    "tests/unit/test_structure.py",
    "tests/e2e/test_site.py",
    "tests/conftest.py",
    "public/manifest.json",
    "prisma/schema.prisma",
]

REQUIRED_ENV_VARS = [
    "NEXT_PUBLIC_SITE_URL",
    "NEXT_PUBLIC_SITE_NAME",
    "DATABASE_URL",
    "NEXTAUTH_URL",
    "NEXTAUTH_SECRET",
    "GOOGLE_CLIENT_ID",
    "GOOGLE_CLIENT_SECRET",
    "NEXT_PUBLIC_GA_MEASUREMENT_ID",
    "MERCADOPAGO_ACCESS_TOKEN",
    "NEXT_PUBLIC_MERCADOPAGO_PUBLIC_KEY",
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_DEPLOYMENT",
    "SMTP_HOST",
    "SMTP_PORT",
    "SMTP_USER",
    "SMTP_PASS",
]

SEO_CHECKS = [
    "title_tag",
    "meta_description",
    "og_tags",
    "twitter_tags",
    "json_ld",
    "sitemap",
    "robots_txt",
    "canonical_url",
]


def validate_files(site_files: list[str]) -> dict[str, Any]:
    """Valida se todos os arquivos obrigatórios existem."""
    missing = []
    present = []

    for required_file in REQUIRED_FILES:
        if required_file in site_files:
            present.append(required_file)
        else:
            missing.append(required_file)

    return {
        "passed": len(missing) == 0,
        "total_required": len(REQUIRED_FILES),
        "present": len(present),
        "missing": missing,
    }


def validate_env_vars(env_vars: list[str]) -> dict[str, Any]:
    """Valida se todas as variáveis de ambiente estão configuradas."""
    missing = []
    present = []

    for var in REQUIRED_ENV_VARS:
        if var in env_vars:
            present.append(var)
        else:
            missing.append(var)

    return {
        "passed": len(missing) == 0,
        "total_required": len(REQUIRED_ENV_VARS),
        "present": len(present),
        "missing": missing,
    }


def validate_seo(seo_data: dict) -> dict[str, Any]:
    """Valida regras de SEO."""
    issues = []

    title = seo_data.get("title", "")
    if len(title) < 30:
        issues.append(f"Title muito curto ({len(title)} chars, mínimo 30)")
    if len(title) > 60:
        issues.append(f"Title muito longo ({len(title)} chars, máximo 60)")

    description = seo_data.get("description", "")
    if len(description) < 120:
        issues.append(f"Description muito curta ({len(description)} chars, mínimo 120)")
    if len(description) > 160:
        issues.append(f"Description muito longa ({len(description)} chars, máximo 160)")

    for tag in ["og_title", "og_description", "og_image"]:
        if not seo_data.get(tag):
            issues.append(f"Open Graph tag '{tag}' ausente")

    if not seo_data.get("json_ld"):
        issues.append("JSON-LD structured data ausente")

    if not seo_data.get("sitemap"):
        issues.append("sitemap.xml não encontrado")

    if not seo_data.get("robots"):
        issues.append("robots.txt não encontrado")

    return {
        "passed": len(issues) == 0,
        "issues": issues,
    }


def validate_database(db_data: dict) -> dict[str, Any]:
    """Valida configuração do banco de dados."""
    issues = []

    required_tables = ["users", "sessions", "accounts", "email_verifications", "payments", "subscriptions"]
    existing_tables = db_data.get("tables", [])

    for table in required_tables:
        if table not in existing_tables:
            issues.append(f"Tabela '{table}' não encontrada no schema")

    if not db_data.get("connection_string"):
        issues.append("Connection string não configurada")

    return {
        "passed": len(issues) == 0,
        "issues": issues,
    }


def main(req: func.HttpRequest) -> func.HttpResponse:
    """Endpoint principal de validação."""
    logging.info("Validação de estrutura do site iniciada")

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Body JSON inválido"}),
            status_code=400,
            mimetype="application/json",
        )

    site_name = body.get("site_name", "unknown")
    site_files = body.get("files", [])
    env_vars = body.get("env_vars", [])
    seo_data = body.get("seo", {})
    db_data = body.get("database", {})

    # Executar validações
    results = {
        "site_name": site_name,
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        "validations": {
            "files": validate_files(site_files),
            "env_vars": validate_env_vars(env_vars),
            "seo": validate_seo(seo_data),
            "database": validate_database(db_data),
        },
    }

    # Calcular score geral
    validations = results["validations"]
    total_checks = 4
    passed_checks = sum(1 for v in validations.values() if v.get("passed", False))
    results["overall"] = {
        "passed": passed_checks == total_checks,
        "score": f"{passed_checks}/{total_checks}",
        "percentage": round((passed_checks / total_checks) * 100, 1),
    }

    status_code = 200 if results["overall"]["passed"] else 422

    return func.HttpResponse(
        json.dumps(results, indent=2, ensure_ascii=False),
        status_code=status_code,
        mimetype="application/json",
    )
