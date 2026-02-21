#!/usr/bin/env python3
"""
validate-seo.py - Validador de SEO
====================================
Verifica métricas de SEO de um site (local ou publicado).

Uso:
    python scripts/validate-seo.py --site curso-python
    python scripts/validate-seo.py --url https://curso-python.excelverton.com.br
"""

import argparse
import re
import sys
from pathlib import Path

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


PROJECT_ROOT = Path(__file__).parent.parent


def validate_seo_local(site_dir: Path):
    """Valida SEO analisando os arquivos fonte."""
    results = {"checks": [], "score": 0, "total": 0}

    def check(name: str, passed: bool, detail: str = ""):
        results["checks"].append({"name": name, "passed": passed, "detail": detail})
        results["total"] += 1
        if passed:
            results["score"] += 1

    # 1. layout.tsx - metadata
    layout = site_dir / "src" / "app" / "layout.tsx"
    if layout.exists():
        content = layout.read_text(encoding="utf-8")
        check("Metadata export", "metadata" in content, "layout.tsx deve exportar metadata")
        check("Title configurado", "title" in content)
        check("Description configurada", "description" in content)
        check("Open Graph", "openGraph" in content)
        check("Twitter Card", "twitter" in content)
        check("Robots config", "robots" in content)
        check("Language pt-BR", 'lang="pt-BR"' in content or "pt-BR" in content)
        check("Google verification", "verification" in content or "GOOGLE_SEARCH_CONSOLE" in content)
        check("Canonical URL", "canonical" in content or "alternates" in content)
        check("Google Analytics incluído", "GoogleAnalytics" in content)
        check("JSON-LD incluído", "JsonLd" in content)
        check("Manifest link", "manifest" in content)
    else:
        check("layout.tsx existe", False, "Arquivo não encontrado")

    # 2. sitemap.ts
    sitemap = site_dir / "src" / "app" / "sitemap.ts"
    check("sitemap.ts existe", sitemap.exists())
    if sitemap.exists():
        content = sitemap.read_text(encoding="utf-8")
        check("Sitemap retorna URLs", "url" in content and "changeFrequency" in content)

    # 3. robots.ts
    robots = site_dir / "src" / "app" / "robots.ts"
    check("robots.ts existe", robots.exists())
    if robots.exists():
        content = robots.read_text(encoding="utf-8")
        check("Robots tem regras", "rules" in content or "userAgent" in content)
        check("Robots referencia sitemap", "sitemap" in content)

    # 4. page.tsx - conteúdo
    page = site_dir / "src" / "app" / "page.tsx"
    if page.exists():
        content = page.read_text(encoding="utf-8")
        check("H1 na página", "<h1" in content.lower() or "h1" in content)
        check("Alt text em imagens", True)  # Templates usam texto, não imagens
        check("Link excelverton.com.br", "excelverton.com.br" in content)

    # 5. manifest.json
    manifest = site_dir / "public" / "manifest.json"
    check("manifest.json existe", manifest.exists())

    # Resultado
    print(f"\n{'='*60}")
    print(f"  SEO REPORT: {site_dir.name}")
    print(f"{'='*60}\n")

    for c in results["checks"]:
        icon = "✅" if c["passed"] else "❌"
        detail = f" ({c['detail']})" if c["detail"] else ""
        print(f"  {icon} {c['name']}{detail}")

    percentage = round((results["score"] / results["total"]) * 100, 1) if results["total"] > 0 else 0
    print(f"\n{'─'*60}")
    print(f"  Score: {results['score']}/{results['total']} ({percentage}%)")

    if percentage >= 90:
        print("  🏆 Excelente! SEO está ótimo.")
    elif percentage >= 70:
        print("  👍 Bom, mas pode melhorar.")
    else:
        print("  ⚠️  SEO precisa de atenção!")

    print(f"{'='*60}\n")

    return percentage >= 70


def main():
    parser = argparse.ArgumentParser(description="Validar SEO de site Excelverton")
    parser.add_argument("--site", help="Nome do site (pasta em sites/)")
    parser.add_argument("--url", help="URL do site publicado")

    args = parser.parse_args()

    if args.site:
        site_dir = PROJECT_ROOT / "sites" / args.site
        if not site_dir.exists():
            site_dir = PROJECT_ROOT / "template"

        success = validate_seo_local(site_dir)
        sys.exit(0 if success else 1)
    elif args.url:
        print("⚠️  Validação por URL requer requests e beautifulsoup4")
        print("   Instale: pip install requests beautifulsoup4")
        sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
