#!/usr/bin/env python3
"""
deploy-ftp.py - Deploy Automático via FTP (HostGator)
======================================================
Faz deploy dos arquivos estáticos (out/) de um site
para o HostGator via FTP.

Uso:
    python scripts/deploy-ftp.py --site curso-python
    python scripts/deploy-ftp.py --site curso-python --dry-run
"""

import argparse
import ftplib
import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent


def deploy_ftp(site_name: str, dry_run: bool = False):
    """Deploy via FTP para HostGator."""

    site_dir = PROJECT_ROOT / "sites" / site_name
    out_dir = site_dir / "out"

    if not out_dir.exists():
        print(f"❌ Diretório out/ não encontrado em {site_dir}")
        print("   Execute primeiro: cd sites/{site_name} && npm run build")
        sys.exit(1)

    # Carregar credenciais do .env do site
    env_file = site_dir / ".env"
    env_vars = {}
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key.strip()] = value.strip()

    ftp_host = env_vars.get("FTP_HOST") or os.environ.get("FTP_HOST", "")
    ftp_user = env_vars.get("FTP_USER") or os.environ.get("FTP_USER", "")
    ftp_pass = env_vars.get("FTP_PASS") or os.environ.get("FTP_PASS", "")
    ftp_remote = env_vars.get("FTP_REMOTE_DIR") or os.environ.get("FTP_REMOTE_DIR", "/public_html")

    subdomain = env_vars.get("NEXT_PUBLIC_SITE_URL", "").replace("https://", "").replace("http://", "")
    if subdomain and subdomain != "excelverton.com.br":
        # Subdomínio: pasta separada
        sub_name = subdomain.split(".")[0]
        ftp_remote = f"/public_html/{sub_name}"

    if not all([ftp_host, ftp_user, ftp_pass]):
        print("❌ Credenciais FTP não configuradas.")
        print("   Configure FTP_HOST, FTP_USER, FTP_PASS no .env")
        sys.exit(1)

    print(f"\n🚀 Deploy FTP: {site_name}")
    print(f"   Host: {ftp_host}")
    print(f"   Usuário: {ftp_user}")
    print(f"   Diretório remoto: {ftp_remote}")
    print(f"   Arquivos locais: {out_dir}")

    if dry_run:
        print("\n🔍 DRY RUN - Listando arquivos que seriam enviados:\n")
        count = 0
        for local_file in out_dir.rglob("*"):
            if local_file.is_file():
                rel = local_file.relative_to(out_dir)
                print(f"   📄 {rel}")
                count += 1
        print(f"\n   Total: {count} arquivos")
        return

    print("\n📡 Conectando ao FTP...")

    try:
        ftp = ftplib.FTP(ftp_host)
        ftp.login(ftp_user, ftp_pass)
        print(f"   ✅ Conectado: {ftp.getwelcome()}")

        # Criar diretório remoto se não existir
        try:
            ftp.cwd(ftp_remote)
        except ftplib.error_perm:
            print(f"   📁 Criando diretório: {ftp_remote}")
            _make_dirs(ftp, ftp_remote)
            ftp.cwd(ftp_remote)

        # Upload recursivo
        count = 0
        errors = 0

        for local_file in out_dir.rglob("*"):
            if local_file.is_file():
                rel_path = local_file.relative_to(out_dir)
                remote_path = str(rel_path).replace("\\", "/")

                # Criar diretórios remotos
                remote_dir = str(rel_path.parent).replace("\\", "/")
                if remote_dir and remote_dir != ".":
                    try:
                        _make_dirs(ftp, f"{ftp_remote}/{remote_dir}")
                    except Exception:
                        pass

                try:
                    ftp.cwd(ftp_remote)
                    if remote_dir and remote_dir != ".":
                        ftp.cwd(remote_dir)

                    with open(local_file, "rb") as f:
                        ftp.storbinary(f"STOR {local_file.name}", f)
                    count += 1
                    print(f"   ✅ {remote_path}")
                except Exception as e:
                    errors += 1
                    print(f"   ❌ {remote_path}: {e}")

        ftp.quit()

        print(f"\n{'='*50}")
        print(f"  Deploy concluído!")
        print(f"  ✅ Enviados: {count} arquivos")
        if errors:
            print(f"  ❌ Erros: {errors}")
        print(f"{'='*50}\n")

    except ftplib.error_perm as e:
        print(f"❌ Erro de permissão FTP: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro FTP: {e}")
        sys.exit(1)


def _make_dirs(ftp: ftplib.FTP, path: str):
    """Cria diretórios recursivamente no FTP."""
    dirs = path.strip("/").split("/")
    current = ""
    for d in dirs:
        current += f"/{d}"
        try:
            ftp.cwd(current)
        except ftplib.error_perm:
            try:
                ftp.mkd(current)
            except ftplib.error_perm:
                pass


def main():
    parser = argparse.ArgumentParser(description="Deploy de site via FTP")
    parser.add_argument("--site", required=True, help="Nome do site")
    parser.add_argument("--dry-run", action="store_true", help="Listar arquivos sem enviar")

    args = parser.parse_args()
    deploy_ftp(args.site, args.dry_run)


if __name__ == "__main__":
    main()
