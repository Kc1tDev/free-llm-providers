"""
============================================================
 Cerebras
============================================================
Endpoint: https://api.cerebras.ai/v1
Biblioteca: openai (compativel via base_url)

Pega sua API key gratis em: https://cloud.cerebras.ai
(Inferencia ultra-rapida em hardware proprio: Llama 4 Scout a 2600+ tokens/s.)

A Cerebras fala o mesmo "idioma" da OpenAI, entao usamos a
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
#   OPCAO 2: deixe "" e defina a variavel de ambiente CEREBRAS_API_KEY.
#
# Pegue a chave gratis em: https://cloud.cerebras.ai
# ============================================================
API_KEY = "" or os.getenv("CEREBRAS_API_KEY", "")

# Endpoint OpenAI-compativel da Cerebras.
BASE_URL = "https://api.cerebras.ai/v1"

# Modelo (maio/2026). Outras opcoes: "llama-4-scout-17b-16e-instruct",
# "qwen-3-32b", "gpt-oss-120b"
MODEL = "gpt-oss-120b"

# O mesmo prompt usado em todos os 5 scripts, pra comparar de forma justa.
PROMPT = "escreva uma funcao Python que calcula media, mediana e moda de uma lista"


def main():
    # Aviso amigavel caso voce tenha esquecido de colocar a chave.
    if not API_KEY.strip() or API_KEY.startswith("COLE_"):
        print("ERRO: defina a sua API key na variavel API_KEY no topo do arquivo.")
        return

    # Cria o cliente apontando para o endpoint da Cerebras.
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    print("Provedor: Cerebras")
    print(f"Modelo solicitado: {MODEL}")
    print(f"Prompt: {PROMPT}\n")
    print("Enviando requisicao...\n")

    # Cronometro: medimos so o tempo da chamada de rede + geracao.
    inicio = time.perf_counter()
    try:
        resposta = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": PROMPT}],
        )
    except AuthenticationError:
        print("ERRO: API key invalida ou ausente. Confira a variavel API_KEY.")
        return
    except RateLimitError:
        print("ERRO: limite de requisicoes atingido (rate limit). Aguarde e tente de novo.")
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
