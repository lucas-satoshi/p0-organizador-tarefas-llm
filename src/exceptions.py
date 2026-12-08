"""Excecoes de dominio para tratamento controlado de falhas na aplicacao."""


class OrganizadorErro(Exception):
    """Excecao base para erros previsiveis da aplicacao."""


class EntradaInvalidaErro(OrganizadorErro):
    """Erro lancado quando a entrada textual do usuario e invalida ou vazia."""


class ConfiguracaoErro(OrganizadorErro):
    """Erro lancado quando alguma configuracao do ambiente e invalida."""


class CredencialAusenteErro(ConfiguracaoErro):
    """Erro lancado quando a credencial de acesso ao LLM nao foi informada."""


class CredencialInvalidaErro(OrganizadorErro):
    """Erro lancado quando a API rejeita a credencial configurada."""


class ServicoIndisponivelErro(OrganizadorErro):
    """Erro lancado quando o servico do LLM esta temporariamente indisponivel."""


class FalhaComunicacaoErro(OrganizadorErro):
    """Erro lancado quando ocorre falha de rede ou HTTP na comunicacao com a API."""


class TimeoutComunicacaoErro(FalhaComunicacaoErro):
    """Erro lancado quando a chamada ao LLM excede o tempo limite configurado."""


class RespostaInesperadaErro(OrganizadorErro):
    """Erro lancado quando o retorno do LLM vem vazio ou fora do formato esperado."""
