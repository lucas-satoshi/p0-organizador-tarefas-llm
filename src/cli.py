"""Captura de entrada e apresentacao de resultados e erros no terminal."""

import sys

from src.exceptions import EntradaInvalidaErro


def capturar_entrada() -> str:
    """Le anotacoes livres em multiplas linhas ate uma linha em branco."""
    print("=== Organizador de Tarefas com LLM ===")
    print("Cole ou digite suas anotacoes livres.")
    print("Pressione Enter em uma linha em branco para enviar:\n")

    linhas: list[str] = []
    try:
        while True:
            linha = input()
            if linha == "":
                break
            linhas.append(linha)
    except (EOFError, KeyboardInterrupt) as exc:
        if not linhas:
            raise EntradaInvalidaErro("Entrada cancelada ou vazia pelo usuario.") from exc

    anotacoes = "\n".join(linhas).strip()
    if not anotacoes:
        raise EntradaInvalidaErro(
            "A entrada esta vazia. Digite ou cole ao menos uma anotacao antes de "
            "pressionar Enter em branco."
        )

    return anotacoes


def apresentar_resultado(texto_organizado: str) -> None:
    """Exibe no terminal a lista estruturada gerada pelo modelo."""
    print("\n=== Lista Estruturada de Tarefas ===\n")
    print(texto_organizado.strip())


def apresentar_erro(erro: Exception) -> None:
    """Exibe mensagem de erro compreensivel sem stack trace bruto."""
    print(f"\n[Erro] {erro}", file=sys.stderr)
