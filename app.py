"""Ponto de entrada que orquestra o fluxo de organizacao de tarefas."""

import sys

from src.cli import apresentar_erro, apresentar_resultado, capturar_entrada
from src.config import carregar_configuracao
from src.exceptions import OrganizadorErro
from src.llm_client import chamar_modelo, preparar_solicitacao, tratar_resposta


def executar_fluxo() -> int:
    """Executa as seis etapas do fluxo principal com tratamento controlado de erros."""
    try:
        config = carregar_configuracao()
        anotacoes = capturar_entrada()
        solicitacao = preparar_solicitacao(anotacoes, config)
        print("\nEnviando solicitacao ao modelo...")
        dados_resposta = chamar_modelo(solicitacao, timeout=config.timeout)
        resultado = tratar_resposta(dados_resposta)
        apresentar_resultado(resultado)
        return 0
    except OrganizadorErro as erro:
        apresentar_erro(erro)
        return 1
    except Exception:
        apresentar_erro(
            Exception("Ocorreu um erro inesperado ao executar a aplicacao.")
        )
        return 1


if __name__ == "__main__":
    sys.exit(executar_fluxo())
