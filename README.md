# Terraform AI Reviewer

Uma ferramenta de linha de comando (CLI) desenvolvida em Python que atua como um Arquiteto Cloud automatizado. Utilizando a inteligência artificial do Google Gemini orquestrada pelo LangChain, o sistema realiza análises estáticas e revisões de código de Infraestrutura como Código (IaC) escrito em Terraform, com foco em ambientes AWS.

## 🚀 Funcionalidades

O agente analisa os arquivos `.tf` e gera um relatório técnico estruturado no terminal contendo:
* **Resumo dos Recursos:** Levantamento claro de toda a infraestrutura que está sendo provisionada.
* **Avaliação de Segurança e Falhas:** Identificação de portas expostas (ex: 0.0.0.0/0 em SSH/HTTP), permissões excessivas, credenciais hardcoded e violações de boas práticas de segurança na nuvem.
* **Oportunidades de Refatoração:** Recomendações arquiteturais, como a implementação de variáveis, uso de `data sources`, componentização em módulos e padronização de tags.

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3
* **IA & Orquestração:** LangChain, Google Generative AI (Modelo `gemini-2.5-flash`)
* **Interface:** Rich (para renderização visual de painéis e Markdown no terminal)
* **Infraestrutura Alvo:** Terraform (HCL), Amazon Web Services (AWS)

## 📋 Pré-requisitos

* Python instalado e adicionado ao `PATH` do sistema operacional.
* Git instalado para clonagem do repositório.
* Chave de API ativa gerada no [Google AI Studio](https://aistudio.google.com/).

## ⚙️ Configuração do Ambiente

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/matheuzfz/terraform-ai-reviewer.git]
   cd terraform-ai-reviewer
2. **Crie e ative o ambiente virtual (Windows PowerShell):**
   ```bash
    python -m venv venv
    .\venv\Scripts\activate
3. **Instale as dependências do projeto:**
   ```bash
    pip install -r requirements.txt
3. **Configuração de Credenciais:**
   ```bash
    GOOGLE_API_KEY=sua_chave_de_api_aqui
## 💻 Como Utilizar

1. Insira os arquivos Terraform (.tf) que deseja avaliar dentro do diretório terraform_samples/.
2. Certifique-se de que o ambiente virtual está ativado.
3. Execute o script principal:
   ```bash
    python main.py
4. O sistema lerá todos os arquivos da pasta de amostras, enviará o contexto para a IA e renderizará o relatório de auditoria diretamente no seu terminal com formatação visual.

## 📁 Estrutura do Projeto

```text
terraform-ai-reviewer/
├── terraform_samples/       # Diretório para armazenar os códigos IaC alvo da análise
│   └── main.tf              # Exemplo de código com vulnerabilidades intencionais
├── .env.example             # Template para configuração das variáveis de ambiente
├── .gitignore               # Arquivos e pastas ignorados pelo controle de versão
├── main.py                  # Script principal contendo o agente LangChain e a interface Rich
├── requirements.txt         # Lista de dependências Python
└── README.md                # Documentação do projeto