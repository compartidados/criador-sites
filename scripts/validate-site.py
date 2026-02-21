#!/usr/bin/env python3
"""
validate-site.py - Validador de Conformidade de Sites
======================================================
Verifica se um site segue todos os padrões obrigatórios.
Pode validar localmente ou via Azure Function.

Uso:
    python scripts/validate-site.py --site curso-python
    python scripts/validate-site.py --site curso-python --azure  # via Azure Function
"""

import argparse
import json
import os
import sys
import yaml
from pathlib import Path

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"


def load_standards() -> dict:
    """Carrega padrões do standards.yaml."""
    with open(CONFIG_DIR / "standards.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate_site_local(site_dir: Path) -> dict:
    """Validação local completa."""
    standards = load_standards()
    results = {
        "site": site_dir.name,
        "checks": {},
        "errors": [],
        "warnings": [],
    }

    # 1. Verificar arquivos obrigatórios
    required_files = standards.get("required_files", [])
    missing_files = []
    for f in required_files:
        if not (site_dir / f).exists():
            missing_files.append(f)

    results["checks"]["files"] = {
        "total": len(required_files),
        "present": len(required_files) - len(missing_files),
        "missing": missing_files,
        "passed": len(missing_files) == 0,
    }

    if missing_files:
        results["errors"].append(f"Arquivos ausentes: {', '.join(missing_files[:5])}{'...' if len(missing_files) > 5 else ''}")

    # 2. Verificar .env
    env_file = site_dir / ".env"
    if env_file.exists():
        env_content = env_file.read_text(encoding="utf-8")
        env_vars = []
        for line in env_content.splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                var_name = line.split("=")[0].strip()
                env_vars.append(var_name)

        required_vars = standards.get("required_env_vars", [])
        missing_vars = [v for v in required_vars if v not in env_vars]

        results["checks"]["env_vars"] = {
            "total": len(required_vars),
            "configured": len(required_vars) - len(missing_vars),
            "missing": missing_vars,
            "passed": len(missing_vars) == 0,
        }

        if missing_vars:
            results["warnings"].append(f"Variáveis de ambiente faltando: {', '.join(missing_vars[:5])}")
    else:
        results["checks"]["env_vars"] = {"passed": False, "error": ".env não encontrado"}
        results["warnings"].append("Arquivo .env não encontrado")

    # 3. Verificar SEO no layout.tsx
    layout_file = site_dir / "src" / "app" / "layout.tsx"
    seo_checks = {"passed": True, "issues": []}

    if layout_file.exists():
        content = layout_file.read_text(encoding="utf-8")

        if "metadata" not in content:
            seo_checks["issues"].append("metadata export ausente")
            seo_checks["passed"] = False
        if "openGraph" not in content:
            seo_checks["issues"].append("OpenGraph config ausente")
            seo_checks["passed"] = False
        if "twitter" not in content:
            seo_checks["issues"].append("Twitter Card config ausente")
            seo_checks["passed"] = False
        if "GoogleAnalytics" not in content:
            seo_checks["issues"].append("GoogleAnalytics não incluído no layout")
            seo_checks["passed"] = False
        if "JsonLd" not in content:
            seo_checks["issues"].append("JsonLd não incluído no layout")
            seo_checks["passed"] = False
    else:
        seo_checks = {"passed": False, "issues": ["layout.tsx não encontrado"]}

    results["checks"]["seo"] = seo_checks

    if seo_checks["issues"]:
        results["errors"].extend([f"SEO: {i}" for i in seo_checks["issues"]])

    # 4. Verificar Prisma schema
    schema_file = site_dir / "prisma" / "schema.prisma"
    db_checks = {"passed": True, "issues": []}

    if schema_file.exists():
        content = schema_file.read_text(encoding="utf-8")
        required_models = ["User", "Account", "Session", "EmailVerification", "Payment", "Subscription"]
        for model in required_models:
            if f"model {model}" not in content:
                db_checks["issues"].append(f"Model {model} ausente")
                db_checks["passed"] = False
    else:
        db_checks = {"passed": False, "issues": ["schema.prisma não encontrado"]}

    results["checks"]["database"] = db_checks

    # 5. Verificar segurança (sem secrets hardcoded)
    import re
    security_checks = {"passed": True, "issues": []}
    secret_patterns = [
        (r'GOCSPX-[A-Za-z0-9_-]+', "Google OAuth secret"),
        (r'APP_USR-[A-Za-z0-9_-]{20,}', "Mercado Pago key"),
        (r'sk-[A-Za-z0-9]{20,}', "API key"),
    ]

    src_dir = site_dir / "src"
    if src_dir.exists():
        for code_file in src_dir.rglob("*.ts"):
            content = code_file.read_text(encoding="utf-8", errors="ignore")
            for pattern, name in secret_patterns:
                if re.search(pattern, content):
                    security_checks["issues"].append(f"Possível {name} em {code_file.relative_to(site_dir)}")
                    security_checks["passed"] = False
        for code_file in src_dir.rglob("*.tsx"):
            content = code_file.read_text(encoding="utf-8", errors="ignore")
            for pattern, name in secret_patterns:
                if re.search(pattern, content):
                    security_checks["issues"].append(f"Possível {name} em {code_file.relative_to(site_dir)}")
                    security_checks["passed"] = False

    results["checks"]["security"] = security_checks

    # Resumo
    total_checks = len(results["checks"])
    passed = sum(1 for c in results["checks"].values() if c.get("passed", False))
    results["summary"] = {
        "total_checks": total_checks,
        "passed": passed,
        "failed": total_checks - passed,
        "score": f"{passed}/{total_checks}",
        "percentage": round((passed / total_checks) * 100, 1),
        "overall_passed": passed == total_checks,
    }

    return results


def validate_site_azure(site_dir: Path) -> dict:
    """Validação via Azure Function."""
    if not HAS_REQUESTS:
        print("❌ requests não instalado. Execute: pip install requests")
        sys.exit(1)

    azure_url = os.environ.get("AZURE_FUNCTION_URL", "")
    azure_key = os.environ.get("AZURE_FUNCTION_KEY", "")

    if not azure_url:
        print("❌ AZURE_FUNCTION_URL não configurada")
        sys.exit(1)

    # Coletar dados para enviar à function
    files_list = []
    for f in site_dir.rglob("*"):
        if f.is_file():
            files_list.append(str(f.relative_to(site_dir)))

    payload = {
        "site_name": site_dir.name,
        "files": files_list,
        "env_vars": [],  # Não enviar valores, apenas nomes
        "seo": {},
        "database": {},
    }

    headers = {"x-functions-key": azure_key} if azure_key else {}

    response = requests.post(
        f"{azure_url}/api/validate_structure",
        json=payload,
        headers=headers,
        timeout=30,
    )

    return response.json()


def print_results(results: dict):
    """Exibe resultados formatados."""
    print(f"\n{'='*60}")
    print(f"  VALIDAÇÃO DO SITE: {results.get('site', 'unknown')}")
    print(f"{'='*60}\n")

    checks = results.get("checks", {})

    for check_name, check_data in checks.items():
        passed = check_data.get("passed", False)
        icon = "✅" if passed else "❌"
        print(f"  {icon} {check_name.upper()}")

        if not passed:
            issues = check_data.get("issues", []) or check_data.get("missing", [])
            for issue in issues[:5]:
                print(f"     └─ {issue}")
            if len(issues) > 5:
                print(f"     └─ ... e mais {len(issues) - 5} problemas")
        print()

    # Resumo
    summary = results.get("summary", {})
    print(f"{'─'*60}")
    overall = summary.get("overall_passed", False)
    icon = "✅" if overall else "❌"
    print(f"  {icon} RESULTADO: {summary.get('score', '?')} checks ({summary.get('percentage', 0)}%)")

    errors = results.get("errors", [])
    if errors:
        print(f"\n  ❌ Erros críticos:")
        for e in errors:
            print(f"     • {e}")

    warnings = results.get("warnings", [])
    if warnings:
        print(f"\n  ⚠️  Avisos:")
        for w in warnings:
            print(f"     • {w}")

    print(f"\n{'='*60}\n")

    return overall


def main():
    parser = argparse.ArgumentParser(description="Validar conformidade de site Excelverton")
    parser.add_argument("--site", required=True, help="Nome do site (pasta em sites/)")
    parser.add_argument("--azure", action="store_true", help="Validar via Azure Function")
    parser.add_argument("--json", action="store_true", help="Output em JSON")

    args = parser.parse_args()

    site_dir = PROJECT_ROOT / "sites" / args.site

    if not site_dir.exists():
        # Tenta no template
        site_dir = PROJECT_ROOT / "template"
        if not site_dir.exists():
            print(f"❌ Site '{args.site}' não encontrado em sites/")
            sys.exit(1)

    if args.azure:
        results = validate_site_azure(site_dir)
    else:
        results = validate_site_local(site_dir)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        success = print_results(results)
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
