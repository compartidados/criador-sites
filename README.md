# 🚀 Excelverton - Criador de Sites

Sistema padronizado de criação, validação e deploy automático de sites para o ecossistema Excelverton.

## 📋 Visão Geral

Este repositório é o **centro de controle** de todos os sites do ecossistema `excelverton.com.br`. Ele contém:

- **Template** padronizado (Next.js 14 + TailwindCSS)
- **Scripts de automação** (criar sites, validar, deploy FTP)
- **Testes** unitários e E2E
- **Infraestrutura como Código** (Azure Bicep)
- **Azure Functions** para validação e revisão de código via IA
- **CI/CD** automático via GitHub Actions

## 🏗️ Arquitetura

```
                    ┌─────────────────┐
                    │   GitHub Repo    │
                    │ (branch/site)    │
                    └────────┬────────┘
                             │ push
                    ┌────────▼────────┐
                    │ GitHub Actions   │
                    │ (Validate+Build) │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
     ┌────────▼──────┐ ┌────▼─────┐ ┌──────▼──────┐
     │   HostGator   │ │  Azure   │ │    Azure    │
     │  (FTP Deploy) │ │ Postgres │ │  Functions  │
     │  Sites HTML   │ │  (DB)    │ │ (Validação) │
     └───────────────┘ └──────────┘ └─────────────┘
```

## 🚀 Início Rápido

### Pré-requisitos

- **Node.js** 18+
- **Python** 3.11+
- **Azure CLI** (logado)
- **Git**

### 1. Clonar e Configurar

```bash
git clone https://github.com/contatoexcelverton/criador-sites.git
cd criador-sites
pip install pyyaml pytest requests playwright
```

### 2. Criar um Novo Site

```bash
python scripts/create-site.py --name curso-python --type curso --description "Curso de Python para iniciantes"
```

Isto irá:
- Copiar o template para `sites/curso-python/`
- Configurar `site.config.yaml` com dados específicos
- Substituir placeholders nos arquivos
- Criar branch `site/curso-python`
- Executar testes de validação

### 3. Desenvolver Localmente

```bash
cd sites/curso-python
npm install
npm run dev    # http://localhost:3000
```

### 4. Validar

```bash
python scripts/validate-site.py --site curso-python
python scripts/validate-seo.py --site curso-python
```

### 5. Deploy

```bash
# Manual
python scripts/deploy-ftp.py --site curso-python

# Automático (push na branch)
git push -u origin site/curso-python
```

## 📂 Estrutura do Repositório

```
criador-sites/
├── .copilot-instructions.md    # Regras obrigatórias para o agente IA
├── .github/workflows/          # GitHub Actions (CI/CD)
│   ├── deploy-site.yml         # Deploy automático por branch
│   ├── validate-pr.yml         # Validação em PRs
│   └── deploy-azure.yml       # Deploy das Azure Functions
├── .vscode/                    # Configurações VS Code
│   ├── settings.json           # Força Claude Opus 4.6 + padrões
│   ├── extensions.json         # Extensões recomendadas
│   ├── mcp.json                # MCP servers configurados
│   ├── tasks.json              # Tasks de automação
│   └── launch.json             # Debug configs
├── azure/
│   ├── functions/              # Azure Functions (Python)
│   │   ├── validate_structure/ # Validador de conformidade
│   │   └── ai_code_review/     # Revisão de código com IA
│   └── infra/
│       └── main.bicep          # Infraestrutura Azure (IaC)
├── config/
│   ├── standards.yaml          # Padrões obrigatórios (machine-readable)
│   ├── sites.yaml              # Registro de todos os sites
│   └── .env.template           # Template de variáveis de ambiente
├── scripts/
│   ├── create-site.py          # Criar novo site
│   ├── validate-site.py        # Validar conformidade
│   ├── validate-seo.py         # Validar SEO
│   └── deploy-ftp.py           # Deploy via FTP
├── template/                   # Template Next.js completo
│   ├── src/
│   │   ├── app/                # Pages, layouts, API routes
│   │   ├── components/         # Componentes reutilizáveis
│   │   ├── lib/                # Bibliotecas (auth, db, AI, payments)
│   │   └── types/              # TypeScript types
│   ├── prisma/                 # Schema do banco de dados
│   ├── public/                 # Arquivos estáticos
│   └── tests/                  # Testes (pytest)
└── sites/                      # Sites criados (1 pasta por site)
    └── curso-python/           # Exemplo de site criado
```

## 🔒 Features Obrigatórias (Todo Site)

| Feature | Descrição | Arquivo |
|---------|-----------|---------|
| Google Analytics | Rastreamento | `components/analytics/GoogleAnalytics.tsx` |
| Google Search Console | SEO | Meta tag no `layout.tsx` |
| Google OAuth | Login com Gmail | `lib/auth.ts` + `api/auth/` |
| Verificação Email | Código 6 dígitos | `lib/email.ts` + `api/auth/verify-email/` |
| Mercado Pago | Pagamentos + Assinaturas | `lib/mercadopago.ts` + `api/payments/` |
| Azure AI | Chat com IA | `lib/ai.ts` + `api/ai/chat/` |
| SEO Completo | Meta, OG, JSON-LD, Sitemap | `layout.tsx`, `sitemap.ts`, `robots.ts` |
| PostgreSQL | Banco de dados | `lib/db.ts` + `prisma/schema.prisma` |
| Testes | Unit + E2E | `tests/unit/` + `tests/e2e/` |

## 🌿 Estratégia de Branches

```
main                    # Template base + config + scripts
├── site/curso-python   # Site do curso de Python
├── site/consultoria    # Site de consultoria
├── site/loja-dados     # Loja de dados
└── site/scraper-xyz    # Scraper específico
```

- **`main`**: Template, scripts, config. Nunca contém sites específicos.
- **`site/<nome>`**: Cada site tem sua branch. Push = deploy automático.

## ⚙️ Variáveis de Ambiente

Cada site precisa de um `.env` com:

| Variável | Descrição |
|----------|-----------|
| `NEXT_PUBLIC_SITE_URL` | URL do site |
| `DATABASE_URL` | PostgreSQL Azure |
| `NEXTAUTH_SECRET` | Secret do NextAuth |
| `GOOGLE_CLIENT_ID` / `SECRET` | Google OAuth |
| `NEXT_PUBLIC_GA_MEASUREMENT_ID` | Google Analytics |
| `MERCADOPAGO_ACCESS_TOKEN` | Mercado Pago |
| `AZURE_OPENAI_ENDPOINT` / `API_KEY` | Azure OpenAI |
| `SMTP_HOST` / `USER` / `PASS` | Email SMTP |

## 🤖 MCP Servers Configurados

O VS Code está configurado com 8 MCP servers:

1. **filesystem** - Acesso ao sistema de arquivos
2. **github** - Operações GitHub (repos, issues, PRs)
3. **postgres** - Consultas ao banco Azure PostgreSQL
4. **fetch** - Requisições HTTP
5. **memory** - Memória persistente do agente
6. **sequential-thinking** - Raciocínio estruturado
7. **puppeteer** - Automação de browser
8. **brave-search** - Buscas na web

## 🧪 Testes

```bash
# Todos os testes
cd sites/<nome>
python -m pytest tests/ -v

# Apenas unitários
python -m pytest tests/unit/ -v

# Apenas E2E
python -m pytest tests/e2e/ -v -m e2e

# Com relatório
python -m pytest tests/ --tb=short --html=report.html
```

## 📦 Deploy

### Automático (GitHub Actions)

Push em branch `site/*` → GitHub Actions executa:
1. Validar estrutura (`validate-site.py`)
2. Validar SEO (`validate-seo.py`)
3. Executar testes unitários
4. Build do Next.js (`npm run build`)
5. Deploy FTP para HostGator

### Manual

```bash
# 1. Build
cd sites/<nome>
npm run build

# 2. Deploy FTP
python scripts/deploy-ftp.py --site <nome>
```

## 🔧 Azure Resources

| Recurso | Tipo | Uso |
|---------|------|-----|
| `tathi-openai` | Azure OpenAI | IA (gpt-4o-mini, gpt-4.1-mini) |
| `tathi-deploy-api-v2` | Function App | Validação + Code Review |
| `tathideploystorage` | Storage Account | Storage das Functions |
| PostgreSQL (Bicep) | Flexible Server | Banco de dados central |

### Deploy Infraestrutura

```bash
az deployment group create \
  --resource-group tathi-deploy-rg \
  --template-file azure/infra/main.bicep \
  --parameters administratorLogin=excelverton
```

## 📏 Padrões de Código

- **Sites**: `kebab-case` (ex: `curso-python`)
- **Branches**: `site/<nome>` (ex: `site/curso-python`)
- **Componentes React**: `PascalCase`
- **Funções/variáveis**: `camelCase`
- **Arquivos Python**: `snake_case`
- **Tabelas DB**: `snake_case`
- **Modelo IA**: Claude Opus 4.6 (forçado via VS Code settings)

## 📄 Licença

Propriedade de Excelverton. Todos os direitos reservados.
