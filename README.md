# P0 — Organizador de Tarefas com LLM

Aplicação de linha de comando (CLI) em Python que transforma anotações livres em uma lista estruturada de tarefas usando a API REST do Google Gemini.

> **Marco atual:** `p0-intermediario` (organização modular, tratamento de erros, `.env.example` e evolução via branch + Pull Request).

## Problema, Usuário e Justificativa

Uma pessoa que realiza atividades diárias de estudo ou trabalho precisa transformar anotações livres e desorganizadas em uma lista estruturada de tarefas (ação, prioridade e prazo), porque atualmente enfrenta dificuldade para identificar rapidamente o que precisa executar e em qual ordem.

- **Usuário-alvo:** estudantes e profissionais que registram pendências de forma rápida e informal.
- **Por que usar um LLM:** anotações cotidianas misturam contexto com pendências e usam expressões relativas de urgência e prazo (como *"urgente"*, *"hoje à noite"*, *"até sexta"* ou *"quando der"*), exigindo interpretação semântica que regras fixas não tratam de forma confiável.

## Limites do Projeto

- **Dentro do escopo:** execução local via terminal (CLI), chamada HTTP REST a um único LLM, entrada e saída textuais, proteção de credenciais em variáveis de ambiente e tratamento controlado de erros previsíveis.
- **Fora do escopo:** interface gráfica ou web, aplicativo móvel, banco de dados, autenticação de usuários, RAG, múltiplos agentes ou implantação em nuvem.

## Arquitetura e Separação de Responsabilidades

O fluxo foi dividido em responsabilidades independentes:

| Arquivo | Responsabilidade |
| --- | --- |
| [`app.py`](app.py) | Orquestração do fluxo principal e captura segura de exceções |
| [`src/cli.py`](src/cli.py) | **1.** Captura e validação de entrada no terminal e **6.** Apresentação de resultado e erros |
| [`src/config.py`](src/config.py) | **2.** Carregamento e validação de variáveis de ambiente sem expor segredos |
| [`src/llm_client.py`](src/llm_client.py) | **3.** Preparação da solicitação REST, **4.** Chamada HTTP ao modelo e **5.** Tratamento da resposta |
| [`src/exceptions.py`](src/exceptions.py) | Exceções de domínio para cada falha previsível |

## Instalação e Configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/lucas-satoshi/p0-organizador-tarefas-llm.git
cd p0-organizador-tarefas-llm
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar acesso à API Google Gemini

Este projeto consome o endpoint REST oficial `generateContent` do Google Gemini enviando a chave no header `x-goog-api-key` (nunca na URL ou no código-fonte).

1. Gere uma chave gratuita no Google AI Studio em <https://aistudio.google.com/apikey>.
2. Copie o arquivo de modelo `.env.example` para `.env`:
   - **Windows (PowerShell):** `Copy-Item .env.example .env`
   - **Linux / macOS:** `cp .env.example .env`
3. Edite o `.env` substituindo `sua_chave_api_aqui` pela sua chave real.

| Variável | Obrigatória | Padrão | Descrição |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | Sim | — | Chave da API do Google AI Studio |
| `GEMINI_MODEL` | Não | `gemini-3.5-flash-lite` | Identificador do modelo Gemini |
| `GEMINI_API_BASE_URL` | Não | `https://generativelanguage.googleapis.com/v1beta/models` | Endpoint base REST |
| `GEMINI_TIMEOUT` | Não | `30` | Tempo máximo de espera da requisição em segundos |

> **Cuidado:** Nunca versione o arquivo `.env` nem cole chaves reais no terminal, em commits ou em logs.

## Execução

```bash
python app.py
```

Digite ou cole suas anotações livres e pressione **Enter** em uma linha em branco para enviar ao modelo.

## Exemplos de Entrada e Saída

### Exemplo 1 — Entrada válida (chamada real ao Gemini)

**Entrada fornecida no terminal:**

```text
preciso revisar o codigo do P0 hoje a noite urgente
enviar relatorio de estagio ate sexta
comprar cabo usb-c quando der
```

**Saída exibida:**

```text
=== Lista Estruturada de Tarefas ===

Aqui está a lista de tarefas organizada conforme solicitado:

1. **Ação:** Revisar o código do P0
   - **Prioridade:** Alta
   - **Prazo:** Hoje à noite

2. **Ação:** Enviar relatório de estágio
   - **Prioridade:** Média *(Inferida pela urgência menor que a anterior)*
   - **Prazo:** Até sexta-feira

3. **Ação:** Comprar cabo USB-C
   - **Prioridade:** Baixa
   - **Prazo:** Não informado
```

### Exemplo 2 — Saídas controladas em cenários de erro

- **Entrada vazia:**
  ```text
  [Erro] A entrada esta vazia. Digite ou cole ao menos uma anotacao antes de pressionar Enter em branco.
  ```
- **Credencial ausente:**
  ```text
  [Erro] Credencial GEMINI_API_KEY ausente. Defina-a no arquivo .env ou como variavel de ambiente antes de executar a aplicacao.
  ```
- **Credencial inválida:**
  ```text
  [Erro] A credencial configurada em GEMINI_API_KEY e invalida ou nao tem permissao de acesso. Verifique sua chave no Google AI Studio.
  ```

## Testes Realizados (Reais vs. Simulados)

Para garantir a confiabilidade do fluxo sem expor credenciais, os testes foram divididos entre chamadas reais à API e cenários simulados localmente:

- **Testes reais (com chamada ou validação contra o serviço real do Gemini):**
  - Entrada válida com anotações livres reais retornando lista numerada com ação, prioridade e prazo.
  - Credencial inválida (`GEMINI_API_KEY="chave-invalida-de-teste"`) enviada à API real do Gemini, verificando detecção da rejeição e mensagem amigável sem expor a chave.
  - Entrada vazia bloqueada antes de qualquer envio ao modelo.
  - Credencial ausente bloqueada no carregamento de configuração.
- **Testes simulados / induzidos localmente (sem depender de falha real na nuvem):**
  - Falha de comunicação simulada apontando `GEMINI_API_BASE_URL` para um endereço local inacessível (`https://127.0.0.1:1/invalido`).
  - Timeout simulado com `GEMINI_TIMEOUT=0.001`.
  - Configuração inválida simulada com `GEMINI_TIMEOUT=abc` e `GEMINI_API_BASE_URL=url-sem-esquema`.
  - Resposta vazia ou fora de formato verificada diretamente em `tratar_resposta()` com payloads vazios/malformados.
