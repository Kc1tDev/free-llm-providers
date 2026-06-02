"""
============================================================
 OpenRouter
============================================================
Endpoint: https://openrouter.ai/api/v1
Biblioteca: openai (compativel via base_url)

Pega sua API key gratis em: https://openrouter.ai/keys
(Roteia para dezenas de modelos. Modelos com sufixo ":free" sao gratuitos.)

A OpenRouter fala o mesmo "idioma" da OpenAI, entao usamos a
biblioteca `openai` e so trocamos o base_url e a chave.
============================================================
"""

import os
import time

from openai import (
    OpenAI,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)

# ============================================================
# CONFIGURACAO -> sua API key (escolha UMA das opcoes):
#
#   OPCAO 1 (mais simples): cole a sua chave entre as aspas abaixo.
#   OPCAO 2: deixe "" e defina a variavel de ambiente OPENROUTER_API_KEY.
#
# Pegue a chave gratis em: https://openrouter.ai/keys
# ============================================================
API_KEY = "" or os.getenv("OPENROUTER_API_KEY", "")

# Endpoint OpenAI-compativel da OpenRouter.
BASE_URL = "https://openrouter.ai/api/v1"

# Modelo gratuito (maio/2026). O sufixo ":free" indica modelo sem custo.
# Lista atual em: https://openrouter.ai/models?q=free
# OBS: modelos ":free" sao um pool compartilhado e as vezes retornam 429
# ("rate-limited upstream") quando estao congestionados. Se acontecer,
# espere alguns segundos ou troque por outro modelo da lista.
# Outras opcoes que estavam livres: "nvidia/nemotron-3-super-120b-a12b:free",
# "google/gemma-4-26b-a4b-it:free", "poolside/laguna-m.1:free"
MODEL = "google/gemma-4-31b-it:free"

# O mesmo prompt usado em todos os 5 scripts, pra comparar de forma justa.
PROMPT = "escreva uma funcao Python que calcula media, mediana e moda de uma lista"

# (Opcional) Cabecalhos que a OpenRouter usa para ranquear seu app.
# Pode deixar como esta ou personalizar; nao sao obrigatorios.
EXTRA_HEADERS = {
    "HTTP-Referer": "https://github.com/seu-usuario/seu-projeto",
    "X-Title": "Teste Free Models",
}


def main():
    # Aviso amigavel caso voce tenha esquecido de colocar a chave.
    if not API_KEY.strip() or API_KEY.startswith("COLE_"):
        print("ERRO: defina a sua API key na variavel API_KEY no topo do arquivo.")
        return

    # Cria o cliente apontando para o endpoint da OpenRouter.
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    print("Provedor: OpenRouter")
    print(f"Modelo solicitado: {MODEL}")
    print(f"Prompt: {PROMPT}\n")
    print("Enviando requisicao...\n")

    # Cronometro: medimos so o tempo da chamada de rede + geracao.
    inicio = time.perf_counter()
    try:
        resposta = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": PROMPT}],
            extra_headers=EXTRA_HEADERS,
        )
    except AuthenticationError:
        print("ERRO: API key invalida ou ausente. Confira a variavel API_KEY.")
        return
    except RateLimitError as e:
        # No OpenRouter o 429 tem dois motivos possiveis, e o detalhe abaixo
        # diz qual e: (1) limite da SUA conta (req/min ou req/dia) ou
        # (2) modelo ":free" congestionado ("temporarily rate-limited upstream").
        print("ERRO: rate limit (HTTP 429). Aguarde e tente de novo.")
        detalhe = getattr(e, "body", None) or getattr(e, "message", "")
        print(f"Detalhe: {detalhe}")
        return
    except APIConnectionError as e:
        print(f"ERRO de conexao: nao foi possivel falar com o servidor.\nDetalhe: {e}")
        return
    except APIStatusError as e:
        # Qualquer outro erro HTTP (modelo errado, payload invalido, etc.)
        print(f"ERRO da API (HTTP {e.status_code}): {e.message}")
        return
    duracao = time.perf_counter() - inicio

    # Texto gerado pelo modelo.
    texto = resposta.choices[0].message.content

    print("=" * 60)
    print("RESPOSTA:")
    print("=" * 60)
    print(texto)
    print("=" * 60)
    print(f"Modelo usado: {resposta.model}")
    print(f"Tempo de resposta: {duracao:.2f}s")

    # Contagem de tokens (quando o provedor devolve essa info).
    if resposta.usage:
        print(
            f"Tokens: {resposta.usage.prompt_tokens} entrada + "
            f"{resposta.usage.completion_tokens} saida = {resposta.usage.total_tokens} total"
        )


if __name__ == "__main__":
    main()
