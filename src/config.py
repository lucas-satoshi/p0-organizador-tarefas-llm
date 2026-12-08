"""Carregamento e validacao de configuracoes de acesso ao LLM."""

from dataclasses import dataclass, field
import os
from typing import Mapping
from urllib.parse import urlparse

from dotenv import load_dotenv

from src.exceptions import ConfiguracaoErro, CredencialAusenteErro

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_TIMEOUT = 30.0
_PLACEHOLDER_KEYS = {"sua_chave_aqui", "sua_chave_api_aqui"}


@dataclass(frozen=True)
class Configuracao:
    """Parametros necessarios para se comunicar com a API do Gemini."""

    api_key: str = field(repr=False)
    model: str
    api_base_url: str
    timeout: float


def carregar_configuracao(env: Mapping[str, str] | None = None) -> Configuracao:
    """Carrega e valida variaveis de ambiente sem expor valores sensiveis."""
    if env is None:
        load_dotenv(override=False)
        env = os.environ

    api_key = env.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key in _PLACEHOLDER_KEYS:
        raise CredencialAusenteErro(
            "Credencial GEMINI_API_KEY ausente. Defina-a no arquivo .env ou como "
            "variavel de ambiente antes de executar a aplicacao."
        )

    if "GEMINI_MODEL" in env:
        model = env["GEMINI_MODEL"].strip()
        if not model:
            raise ConfiguracaoErro(
                "Configuracao invalida: GEMINI_MODEL nao pode ser vazio."
            )
    else:
        model = DEFAULT_MODEL

    if "GEMINI_API_BASE_URL" in env:
        api_base_url = env["GEMINI_API_BASE_URL"].strip().rstrip("/")
    else:
        api_base_url = DEFAULT_API_BASE_URL

    parsed_url = urlparse(api_base_url)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        raise ConfiguracaoErro(
            "Configuracao invalida: GEMINI_API_BASE_URL deve ser uma URL HTTP/HTTPS valida."
        )

    raw_timeout = env.get("GEMINI_TIMEOUT")
    if raw_timeout is None:
        timeout = DEFAULT_TIMEOUT
    else:
        raw_timeout_clean = raw_timeout.strip()
        try:
            timeout = float(raw_timeout_clean)
        except ValueError as exc:
            raise ConfiguracaoErro(
                "Configuracao invalida: GEMINI_TIMEOUT deve ser um numero positivo em segundos."
            ) from exc
        if timeout <= 0:
            raise ConfiguracaoErro(
                "Configuracao invalida: GEMINI_TIMEOUT deve ser maior que zero."
            )

    return Configuracao(
        api_key=api_key,
        model=model,
        api_base_url=api_base_url,
        timeout=timeout,
    )
