# P0 — Organizador de Tarefas com LLM

Aplicação de linha de comando (CLI) em Python para transformar anotações livres em uma lista estruturada de tarefas.

> **Marco atual:** `p0-basico` (Núcleo funcional). Este projeto evoluirá de forma incremental para os marcos `p0-intermediario` e `p0-avancado`.

## Problema e Contexto

Uma pessoa que realiza atividades diárias de estudo ou trabalho precisa transformar anotações livres e desorganizadas em uma lista estruturada de tarefas (ação, prioridade e prazo), porque atualmente enfrenta dificuldade para identificar rapidamente o que precisa executar e em qual ordem.

- **Usuário-alvo:** estudantes e profissionais que anotam pendências de forma rápida e informal.
- **Por que usar um LLM:** anotações reais misturam contexto com pendências e utilizam expressões relativas de urgência e prazo (ex.: *"urgente"*, *"até sexta"*, *"depois da aula"*), exigindo interpretação semântica que regras fixas não tratam bem.

## Provedor e Modelo Escolhido

- **Provedor:** Google Gemini API via chamada **REST** direta (`generateContent`).
- **Modelo padrão:** `gemini-3.5-flash-lite` (sobrescrevível via variável de ambiente `GEMINI_MODEL`).
- **Credencial:** chave gratuita obtida no Google AI Studio em <https://aistudio.google.com/apikey>.

## Instalação e Configuração

### 1. Clonar e acessar a pasta do projeto

```bash
git clone <URL_DO_REPOSITORIO>
cd <NOME_DA_PASTA>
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

### 4. Configurar a chave da API

Crie um arquivo `.env` na raiz do projeto (não versionado pelo Git) ou defina a variável no terminal:

**Via arquivo `.env`:**

```env
GEMINI_API_KEY=sua_chave_aqui
```

**Via variável de ambiente no Windows (PowerShell):**

```powershell
$env:GEMINI_API_KEY="sua_chave_aqui"
```

**Via variável de ambiente no Linux / macOS:**

```bash
export GEMINI_API_KEY="sua_chave_aqui"
```

## Execução

Com o ambiente virtual ativo e a variável `GEMINI_API_KEY` configurada:

```bash
python app.py
```

Digite ou cole suas anotações livres no terminal e pressione **Enter** em uma linha em branco para enviar ao modelo e receber a lista estruturada com **Ação**, **Prioridade** e **Prazo**.
