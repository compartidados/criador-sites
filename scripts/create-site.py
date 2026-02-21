#!/usr/bin/env python3
"""
create-site.py - Criador Automático de Sites Excelverton
=========================================================
Cria um novo site a partir do template, configura site.config.yaml,
cria branch no Git e executa validação inicial.

Uso:
    python scripts/create-site.py --name curso-python --subdomain curso-python --type curso
    python scripts/create-site.py --name excelverton-principal --type consultoria
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import yaml
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "template"
SITES_DIR = PROJECT_ROOT / "sites"
CONFIG_DIR = PROJECT_ROOT / "config"


def validate_name(name: str) -> bool:
    """Valida que o nome segue kebab-case."""
    return bool(re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', name))


def create_site(name: str, subdomain: str, site_type: str, description: str = ""):
    """Cria um novo site a partir do template."""

    # Validações
    if not validate_name(name):
        print(f"❌ Nome inválido: '{name}'. Use kebab-case (ex: curso-python)")
        sys.exit(1)

    site_dir = SITES_DIR / name
    if site_dir.exists():
        print(f"❌ Site '{name}' já existe em {site_dir}")
        sys.exit(1)

    print(f"\n🚀 Criando site: {name}")
    print(f"   Subdomínio: {subdomain}.excelverton.com.br")
    print(f"   Tipo: {site_type}")
    print(f"   Diretório: {site_dir}\n")

    # 1. Copiar template
    print("📁 Copiando template...")
    shutil.copytree(TEMPLATE_DIR, site_dir)

    # 2. Configurar site.config.yaml
    print("⚙️  Configurando site.config.yaml...")
    config_path = site_dir / "site.config.yaml"

    domain = f"{subdomain}.excelverton.com.br" if subdomain else "excelverton.com.br"
    seo_description = description or f"Site {name.replace('-', ' ').title()} - Excelverton"

    config = {
        "site": {
            "name": name.replace("-", " ").title(),
            "subdomain": subdomain,
            "domain": domain,
            "description": seo_description,
            "type": site_type,
            "status": "desenvolvimento",
            "created_at": datetime.now().strftime("%Y-%m-%d"),
        },
        "seo": {
            "title": f"{name.replace('-', ' ').title()} | Excelverton",
            "description": seo_description,
            "keywords": ["excelverton", name.replace("-", " "), site_type],
        },
        "features": {
            "oauth_google": True,
            "email_verification": True,
            "mercadopago": True,
            "mercadopago_subscriptions": site_type in ["curso", "loja"],
            "ai_chat": True,
            "scraping": site_type == "scraper",
            "admin_panel": site_type in ["curso", "loja", "scraper"],
        },
        "database": {
            "schema": name.replace("-", "_"),
        },
        "analytics": {
            "ga_measurement_id": "G-XXXXXXXXXX",
            "search_console_verification": "",
        },
    }

    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    # 3. Substituir placeholders nos arquivos do template
    print("🔄 Substituindo placeholders...")
    replacements = {
        "{{SITE_NAME}}": config["site"]["name"],
        "{{SUBDOMAIN}}": subdomain,
        "{{DOMAIN}}": domain,
        "{{SITE_DESCRIPTION}}": seo_description,
        "{{SITE_HEADLINE}}": config["site"]["name"],
        "{{SITE_TYPE}}": site_type,
        "{{CREATED_AT}}": config["site"]["created_at"],
        "{{SEO_TITLE}}": config["seo"]["title"],
        "{{SEO_DESCRIPTION}}": config["seo"]["description"],
        "{{KEYWORDS}}": ", ".join(config["seo"]["keywords"]),
        "{{KEYWORD_1}}": config["seo"]["keywords"][1] if len(config["seo"]["keywords"]) > 1 else "",
        "{{KEYWORD_2}}": config["seo"]["keywords"][2] if len(config["seo"]["keywords"]) > 2 else "",
        "{{DB_SCHEMA}}": config["database"]["schema"],
        "{{GA_ID}}": config["analytics"]["ga_measurement_id"],
        "{{SC_VERIFICATION}}": config["analytics"]["search_console_verification"],
        "{{SITE_SHORT_NAME}}": name[:12].title(),
    }

    for file_path in site_dir.rglob("*"):
        if file_path.is_file() and file_path.suffix in [".tsx", ".ts", ".json", ".yaml", ".yml", ".js", ".html", ".css", ".md"]:
            try:
                content = file_path.read_text(encoding="utf-8")
                for placeholder, value in replacements.items():
                    content = content.replace(placeholder, value)
                file_path.write_text(content, encoding="utf-8")
            except (UnicodeDecodeError, PermissionError):
                pass

    # 4. Criar .env a partir do template
    print("🔐 Criando .env a partir do template...")
    env_template_path = CONFIG_DIR / ".env.template"
    env_target_path = site_dir / ".env"

    env_content = env_template_path.read_text(encoding="utf-8")
    env_content = env_content.replace("sub.excelverton.com.br", domain)
    env_content = env_content.replace("Nome do Site", config["site"]["name"])
    env_content = env_content.replace("nome_do_schema", config["database"]["schema"])

    env_target_path.write_text(env_content, encoding="utf-8")

    # 5. Registrar no sites.yaml
    print("📝 Registrando site no catálogo...")
    sites_yaml = CONFIG_DIR / "sites.yaml"
    with open(sites_yaml, "r", encoding="utf-8") as f:
        sites_data = yaml.safe_load(f) or {"sites": []}

    if sites_data["sites"] is None:
        sites_data["sites"] = []

    sites_data["sites"].append({
        "name": name,
        "subdomain": subdomain,
        "domain": domain,
        "branch": f"site/{name}",
        "type": site_type,
        "status": "desenvolvimento",
        "created_at": config["site"]["created_at"],
        "description": seo_description,
        "database_schema": config["database"]["schema"],
    })

    with open(sites_yaml, "w", encoding="utf-8") as f:
        yaml.dump(sites_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    # 6. Criar branch Git
    print(f"🌿 Criando branch site/{name}...")
    try:
        subprocess.run(["git", "checkout", "-b", f"site/{name}"], cwd=str(PROJECT_ROOT), check=True, capture_output=True)
        subprocess.run(["git", "add", "."], cwd=str(PROJECT_ROOT), check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", f"feat: criar site {name} ({site_type})"],
            cwd=str(PROJECT_ROOT), check=True, capture_output=True
        )
        print(f"   ✅ Branch site/{name} criada com commit inicial")
    except subprocess.CalledProcessError as e:
        print(f"   ⚠️  Erro no Git: {e.stderr.decode() if e.stderr else str(e)}")

    # 7. Executar testes de validação
    print("\n🧪 Executando testes de validação...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/unit/test_structure.py", "-v", "--tb=short"],
            cwd=str(site_dir),
            capture_output=True,
            text=True,
            timeout=60,
        )
        print(result.stdout)
        if result.returncode != 0:
            print("⚠️  Alguns testes falharam. Revise os erros acima.")
        else:
            print("✅ Todos os testes passaram!")
    except FileNotFoundError:
        print("⚠️  pytest não encontrado. Instale: pip install pytest pyyaml")
    except subprocess.TimeoutExpired:
        print("⚠️  Testes excederam timeout")

    print(f"\n✅ Site '{name}' criado com sucesso!")
    print(f"   📂 Diretório: {site_dir}")
    print(f"   🌐 URL: https://{domain}")
    print(f"   🌿 Branch: site/{name}")
    print(f"\n📋 Próximos passos:")
    print(f"   1. Edite o .env com suas credenciais reais")
    print(f"   2. Execute: cd sites/{name} && npm install")
    print(f"   3. Execute: npm run dev (para testar local)")
    print(f"   4. Configure subdomínio no HostGator")
    print(f"   5. Push: git push -u origin site/{name}")


def main():
    parser = argparse.ArgumentParser(description="Criar novo site Excelverton")
    parser.add_argument("--name", required=True, help="Nome do site (kebab-case)")
    parser.add_argument("--subdomain", default="", help="Subdomínio (vazio = site raiz)")
    parser.add_argument("--type", default="custom", choices=["consultoria", "curso", "loja", "portfolio", "scraper", "custom"], help="Tipo do site")
    parser.add_argument("--description", default="", help="Descrição do site")

    args = parser.parse_args()

    # Se subdomínio não foi informado, usa o nome
    subdomain = args.subdomain or args.name

    create_site(args.name, subdomain, args.type, args.description)


if __name__ == "__main__":
    main()
