"""Preparacao de solicitacao, chamada REST ao Gemini e tratamento da resposta."""

from dataclasses import dataclass, field
from typing import Any

import requests

from src.config import Configuracao
from src.exceptions import (
    ConfiguracaoErro,
    CredencialInvalidaErro,
    EntradaInvalidaErro,
    FalhaComunicacaoErro,
    RespostaInesperadaErro,
    ServicoIndisponivelErro,
    TimeoutComunicacaoErro,
)


@dataclass(frozen=True)
class SolicitacaoLLM:
    """Estrutura pronta para envio HTTP a API REST do modelo."""

    url: str
    headers: dict[str, str] = field(repr=False)
    payload: dict[str, Any]


def preparar_solicitacao(anotacoes: str, config: Configuracao) -> SolicitacaoLLM:
    """Valida as anotacoes e monta URL, headers e payload para o Gemini."""
    texto_limpo = anotacoes.strip()
    if not texto_limpo:
        raise EntradaInvalidaErro(
            "A entrada esta vazia. Informe ao menos uma anotacao para organizar."
        )

    prompt = (
        "Transforme as anotacoes livres abaixo em uma lista numerada e objetiva de tarefas.\n"
        "Para cada tarefa identificada, informe exatamente:\n"
        "- Acao\n"
        "- Prioridade (Alta, Media ou Baixa)\n"
        "- Prazo (ou 'Nao informado' quando nao houver data/prazo explicito)\n\n"
        f"Anotacoes:\n{texto_limpo}"
    )

    url = f"{config.api_base_url}/{config.model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": config.api_key,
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
    return SolicitacaoLLM(url=url, headers=headers, payload=payload)


def _extrair_detalhe_erro_seguro(response: requests.Response) -> tuple[str, str]:
    """Extrai mensagem e motivo de erro da resposta JSON sem propagar credenciais."""
    try:
        body = response.json()
    except ValueError:
        return "", ""

    if not isinstance(body, dict):
        return "", ""

    error_obj = body.get("error")
    if not isinstance(error_obj, dict):
        return "", ""

    message = str(error_obj.get("message", ""))
    reason = ""
    details = error_obj.get("details")
    if isinstance(details, list):
        for item in details:
            if isinstance(item, dict) and item.get("reason"):
                reason = str(item["reason"])
                break

    return message, reason


def chamar_modelo(solicitacao: SolicitacaoLLM, timeout: float) -> dict[str, Any]:
    """Executa a chamada HTTP POST e converte falhas tecnicas em erros claros."""
    try:
        response = requests.post(
            solicitacao.url,
            headers=solicitacao.headers,
            json=solicitacao.payload,
            timeout=timeout,
        )
    except requests.Timeout as exc:
        raise TimeoutComunicacaoErro(
            "Tempo limite excedido ao aguardar resposta do servico Gemini. "
            "Tente novamente ou aumente GEMINI_TIMEOUT."
        ) from exc
    except requests.ConnectionError as exc:
        raise FalhaComunicacaoErro(
            "Nao foi possivel conectar ao servico Gemini. Verifique sua conexao "
            "com a internet ou o endereco configurado em GEMINI_API_BASE_URL."
        ) from exc
    except requests.RequestException as exc:
        raise FalhaComunicacaoErro(
            "Ocorreu uma falha de comunicacao ao enviar a solicitacao ao modelo."
        ) from exc

    status = response.status_code
    if status >= 400:
        message, reason = _extrair_detalhe_erro_seguro(response)
        msg_lower = message.lower()

        if (
            status in {401, 403}
            or reason == "API_KEY_INVALID"
            or "api key not valid" in msg_lower
            or "api_key_invalid" in msg_lower
        ):
            raise CredencialInvalidaErro(
                "A credencial configurada em GEMINI_API_KEY e invalida ou nao tem "
                "permissao de acesso. Verifique sua chave no Google AI Studio."
            )

        if status == 404:
            raise ConfiguracaoErro(
                "Modelo ou endpoint nao encontrado na API Gemini (HTTP 404). "
                "Verifique GEMINI_MODEL e GEMINI_API_BASE_URL."
            )

        if status == 429:
            raise ServicoIndisponivelErro(
                "Limite de requisicoes (cota) da API Gemini atingido temporariamente "
                "(HTTP 429). Aguarde alguns instantes e tente novamente."
            )

        if status in {500, 502, 503, 504}:
            raise ServicoIndisponivelErro(
                f"O servico Gemini esta temporariamente indisponivel (HTTP {status}). "
                "Tente novamente em alguns instantes."
            )

        raise FalhaComunicacaoErro(
            f"O servico retornou erro HTTP {status} ao processar a solicitacao."
        )

    try:
        dados = response.json()
    except ValueError as exc:
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta que nao esta em formato JSON valido."
        ) from exc

    if not isinstance(dados, dict):
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta em estrutura inesperada."
        )

    return dados


def tratar_resposta(dados_resposta: dict[str, Any]) -> str:
    """Extrai e valida o texto estruturado retornado pelo Gemini."""
    if not isinstance(dados_resposta, dict):
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta vazia ou em formato inesperado. "
            "Tente reformular as anotacoes."
        )

    candidates = dados_resposta.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta vazia ou em formato inesperado. "
            "Tente reformular as anotacoes."
        )

    primeiro = candidates[0]
    if not isinstance(primeiro, dict):
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta vazia ou em formato inesperado. "
            "Tente reformular as anotacoes."
        )

    content = primeiro.get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list):
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta vazia ou em formato inesperado. "
            "Tente reformular as anotacoes."
        )

    textos = [
        part["text"]
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    ]
    resultado = "\n".join(textos).strip()
    if not resultado:
        raise RespostaInesperadaErro(
            "O modelo retornou uma resposta vazia ou em formato inesperado. "
            "Tente reformular as anotacoes."
        )

    return resultado
