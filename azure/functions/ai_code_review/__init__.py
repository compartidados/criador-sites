"""
Azure Function: AI Code Review Agent
======================================
Agente de IA que analisa o código de um site e verifica
se segue os padrões de desenvolvimento da Excelverton.

Usa Azure OpenAI para análise inteligente do código.
"""

import azure.functions as func
import json
import logging
import os
from openai import AzureOpenAI

SYSTEM_PROMPT = """Você é um agente de revisão de código especializado nos padrões de desenvolvimento da Excelverton.

Sua responsabilidade é analisar o código de sites criados e verificar:

1. **Estrutura**: Todos os arquivos obrigatórios estão presentes
2. **SEO**: Meta tags, Open Graph, JSON-LD, sitemap, robots.txt
3. **Auth**: Google OAuth + verificação de email customizada
4. **Pagamentos**: Integração Mercado Pago (checkout + webhook + assinaturas)
5. **IA**: Endpoint Azure OpenAI configurado
6. **Segurança**: Sem credenciais expostas, CORS, headers seguros
7. **Boas práticas**: TypeScript strict, componentes reutilizáveis, clean code
8. **Testes**: Testes unitários e E2E presentes

Para cada item, retorne:
- ✅ se está correto
- ❌ se há problema, com descrição do que corrigir
- ⚠️ se há uma sugestão de melhoria

Retorne um JSON estruturado com suas análises."""


def main(req: func.HttpRequest) -> func.HttpResponse:
    """Analisa código de um site usando Azure OpenAI."""
    logging.info("AI Code Review Agent iniciado")

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Body JSON inválido"}),
            status_code=400,
            mimetype="application/json",
        )

    site_name = body.get("site_name", "unknown")
    code_files = body.get("code_files", {})  # {filename: content}

    if not code_files:
        return func.HttpResponse(
            json.dumps({"error": "Nenhum arquivo de código fornecido"}),
            status_code=400,
            mimetype="application/json",
        )

    # Montar contexto para a IA
    code_context = "\n\n".join(
        f"=== {filename} ===\n{content}" for filename, content in code_files.items()
    )

    try:
        client = AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-02-01"),
        )

        response = client.chat.completions.create(
            model=os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Analise o site '{site_name}' com os seguintes arquivos:\n\n{code_context}",
                },
            ],
            max_tokens=2000,
            temperature=0.3,
            response_format={"type": "json_object"},
        )

        review = response.choices[0].message.content

        return func.HttpResponse(
            json.dumps(
                {
                    "site_name": site_name,
                    "review": json.loads(review) if review else {},
                    "model": response.model,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                        "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                    },
                },
                indent=2,
                ensure_ascii=False,
            ),
            status_code=200,
            mimetype="application/json",
        )

    except Exception as e:
        logging.error(f"AI Code Review error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": f"Erro na análise: {str(e)}"}),
            status_code=500,
            mimetype="application/json",
        )
