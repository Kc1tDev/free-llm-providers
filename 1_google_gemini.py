"""
============================================================
 Google AI Studio (Gemini)
============================================================
Endpoint: generativelanguage.googleapis.com
Biblioteca: google-genai (SDK oficial do Google)

Pega sua API key gratis em: https://aistudio.google.com/apikey

Por que aqui usamos a lib propria (google-genai) e nao a `openai`?
O Gemini ate tem um endpoint compativel com OpenAI, mas a forma
"nativa" e mais simples e mostra o jeito recomendado pelo Google.
============================================================
"""

import os
import time

from google import genai
from google.genai import errors

# ============================================================
# CONFIGURACAO -> sua API key (escolha UMA das opcoes):
#
#   OPCAO 1 (mais simples): cole a sua chave entre as aspas abaixo.
#   OPCAO 2: deixe "" e defina a variavel de ambiente GOOGLE_API_KEY.
#
# Pegue a chave gratis em: https://aistudio.google.com/apikey
# ============================================================
API_KEY = "" or os.getenv("GOOGLE_API_KEY", "")

# Modelo rapido e gratuito do Gemini (maio/2026).
# Outras opcoes: "gemini-2.5-pro", "gemini-2.5-flash-lite"
MODEL = "gemini-2.5-flash"  # Modelo rapido e gratuito do Gemini (maio/2026).

# O mesmo prompt usado em todos os 5 scripts, pra comparar de forma justa.
PROMPT = "escreva uma funcao Python que calcula media, mediana e moda de uma lista"


def main():
    # Aviso amigavel caso voce tenha esquecido de colocar a chave.
    if not API_KEY.strip() or API_KEY.startswith("COLE_"):
        print("ERRO: defina a sua API key na variavel API_KEY no topo do arquivo.")
        return

    # Cria o cliente do Gemini com a sua chave.
    client = genai.Client(api_key=API_KEY)

    print("Provedor: Google AI Studio (Gemini)")
    print(f"Modelo solicitado: {MODEL}")
    print(f"Prompt: {PROMPT}\n")
    print("Enviando requisicao...\n")

    # Cronometro: medimos so o tempo da chamada de rede + geracao.
    inicio = time.perf_counter()
    try:
        resposta = client.models.generate_content(
            model=MODEL,
            contents=PROMPT,
        )
    except errors.ClientError as e:
        # Erros 4xx: chave invalida (401/403) ou modelo inexistente (404).
        print(f"ERRO do cliente (HTTP {e.code}): {e.message}")
        return
    except errors.ServerError as e:
        # Erros 5xx: problema do lado do Google. Geralmente e so tentar de novo.
        print(f"ERRO do servidor (HTTP {e.code}): {e.message}")
        return
    except errors.APIError as e:
        # Qualquer outro erro vindo da API.
        print(f"ERRO da API: {e}")
        return
    except Exception as e:
        # Sem internet, DNS, timeout, etc.
        print(f"ERRO de conexao: nao foi possivel falar com o servidor.\nDetalhe: {e}")
        return
    duracao = time.perf_counter() - inicio

    # Texto gerado pelo modelo.
    texto = resposta.text

    print("=" * 60)
    print("RESPOSTA:")
    print("=" * 60)
    print(texto)
    print("=" * 60)
    print(f"Modelo usado: {resposta.model_version}")
    print(f"Tempo de resposta: {duracao:.2f}s")

    # Contagem de tokens (quando o provedor devolve essa info).
    uso = resposta.usage_metadata
    if uso:
        print(
            f"Tokens: {uso.prompt_token_count} entrada + "
            f"{uso.candidates_token_count} saida = {uso.total_token_count} total"
        )


if __name__ == "__main__":
    main()
