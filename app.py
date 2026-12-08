import os
import sys

import requests
from dotenv import load_dotenv


DEFAULT_MODEL = "gemini-3.5-flash-lite"
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


def main() -> None:
    """Executa o fluxo basico de organizacao de anotacoes via Gemini API REST."""
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    if not api_key:
        print(
            "Erro: variavel GEMINI_API_KEY nao configurada. "
            "Defina-a no ambiente ou em um arquivo .env local."
        )
        sys.exit(1)

    print("=== Organizador de Tarefas com LLM (Nivel Basico) ===")
    print("Cole ou digite suas anotacoes livres.")
    print("Pressione Enter em uma linha em branco para enviar:\n")

    linhas = []
    try:
        while True:
            linha = input()
            if linha == "":
                break
            linhas.append(linha)
    except (EOFError, KeyboardInterrupt):
        print("\nEntrada cancelada pelo usuario.")
        sys.exit(1)

    anotacoes = "\n".join(linhas).strip()
    if not anotacoes:
        print("Nenhuma anotacao informada.")
        sys.exit(1)

    prompt = (
        "Transforme as anotacoes livres abaixo em uma lista numerada e objetiva de tarefas.\n"
        "Para cada tarefa identificada, informe exatamente:\n"
        "- Acao\n"
        "- Prioridade (Alta, Media ou Baixa)\n"
        "- Prazo (ou 'Nao informado' quando nao houver data/prazo explicito)\n\n"
        f"Anotacoes:\n{anotacoes}"
    )

    url = f"{API_BASE_URL}/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                ]
            }
        ]
    }

    print("\nEnviando solicitacao ao modelo...")
    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()

    data = response.json()
    resultado = data["candidates"][0]["content"]["parts"][0]["text"]

    print("\n=== Lista Estruturada de Tarefas ===\n")
    print(resultado.strip())


if __name__ == "__main__":
    main()
