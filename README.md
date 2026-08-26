<div align="center">

# 🛡️ Terraform AI Reviewer

### Auditor Automatizado de Segurança e Arquitetura Cloud IaC (AWS) com IA Generativa

[![CI Pipeline](https://github.com/matheuzfz/terraform-ai-reviewer/actions/workflows/ci.yml/badge.svg)](https://github.com/matheuzfz/terraform-ai-reviewer/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Terraform](https://img.shields.io/badge/Terraform-HCL-844FBA?style=for-the-badge&logo=terraform&logoColor=white)](https://www.terraform.io/)
[![AWS](https://img.shields.io/badge/AWS-Cloud%20Security-232F3E?style=for-the-badge&logo=amazonwebservices&logoColor=white)](https://aws.amazon.com/)
[![LangChain](https://img.shields.io/badge/LangChain-Orchestration-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://aistudio.google.com/)
[![Rich](https://img.shields.io/badge/Rich-Terminal%20UI-007ACC?style=for-the-badge)](https://github.com/Textualize/rich)
[![License](https://img.shields.io/badge/License-MIT-2ea44f?style=for-the-badge)](LICENSE)

<p align="center">
  <b>Uma CLI poderosa e elegante para análise estática, detecção de vulnerabilidades e refatoração de código Terraform para infraestruturas AWS.</b>
</p>

</div>

---

## 📖 Visão Geral

O **Terraform AI Reviewer** é uma ferramenta de linha de comando (CLI) desenvolvida em Python que atua como um **Arquiteto Cloud Sênior e Auditor de DevSecOps** automatizado.

Integrando o framework **LangChain** aos modelos de linguagem **Google Gemini** (com suporte nativo ao `gemini-2.5-flash`), a ferramenta analisa arquivos de Infraestrutura como Código (`.tf`), avalia conformidade com o **AWS Well-Architected Framework** e o **CIS AWS Foundations Benchmark**, aponta falhas de segurança por níveis de severidade e sugere a versão refatorada do código com remediações em HCL.

Toda a experiência no terminal é enriquecida com a biblioteca **Rich**, fornecendo tabelas de arquivos, animações de processamento (*spinners*) e relatórios estruturados com realce de sintaxe.

---

## 🏛️ Arquitetura e Fluxo de Funcionamento

O diagrama abaixo ilustra o ciclo de vida completo de uma auditoria executada pela CLI:

```mermaid
flowchart TD
    subgraph Entrada["1. Entrada do Usuário & CLI"]
        User([Engenheiro / Desenvolvedor]) -->|Executa comando| CLI[CLI Parser - argparse]
        Flags["Flags: --dir, --file, --model, --output"] -.-> CLI
    end

    subgraph Coleta["2. Coleta & Validação de Código"]
        CLI --> Scanner[File Scanner & Validator - pathlib]
        Scanner -->|Varredura recursiva| TFDir[(Diretório de Amostras / .tf)]
        TFDir -->|Leitura segura UTF-8| Scanner
        Scanner -->|Exibe tabela de arquivos| RichTable[Tabela Rich no Terminal]
    end

    subgraph Orquestracao["3. Orquestração IA & DevSecOps"]
        Scanner -->|Código HCL Consolidado| LangChainEngine[LangChain Prompt Engine]
        Env[(GOOGLE_API_KEY .env)] -->|Autenticação| GeminiAPI[Google Gemini LLM]
        LangChainEngine -->|Prompt Especializado AWS & CIS| GeminiAPI
    end

    subgraph Saida["4. Renderização & Exportação"]
        GeminiAPI -->|Relatório Markdown Estruturado| RichRenderer[Rich Console & Markdown Engine]
        RichRenderer -->|Painel Interativo e Métricas| Terminal([Terminal Formatado])
        RichRenderer -.->|Flag --output| MarkdownFile[Arquivo de Relatório .md]
    end

    style Entrada fill:#1E293B,stroke:#38BDF8,stroke-width:2px,color:#fff
    style Coleta fill:#1E293B,stroke:#A855F7,stroke-width:2px,color:#fff
    style Orquestracao fill:#1E293B,stroke:#F59E0B,stroke-width:2px,color:#fff
    style Saida fill:#1E293B,stroke:#10B981,stroke-width:2px,color:#fff
```

---

## 🚀 Principais Funcionalidades

- **🚨 Auditoria de Segurança Especializada em AWS**:
  - Detecção de portas sensíveis expostas publicamente (`0.0.0.0/0` em SSH 22, RDP 3389, HTTP/HTTPS, MySQL 3306, PostgreSQL 5432).
  - Identificação de credenciais ou segredos em texto claro (*hardcoded*).
  - Verificação de políticas de bucket S3 e ausência de bloqueio de acesso público (`aws_s3_account_public_access_block`).
  - Verificação de criptografia em repouso e trânsito (EBS, RDS, S3, KMS).
  - Validação de configurações do **IMDSv2** em instâncias EC2 (`http_tokens = "required"`).
- **🏷️ Classificação por Níveis de Severidade**:
  - 🔴 **Crítica**: Risco imediato de invasão ou vazamento de dados.
  - 🟠 **Alta**: Não conformidades graves de segurança e criptografia.
  - 🟡 **Média**: Falta de redundância, retenção de backups ou monitoramento.
  - 🔵 **Baixa / Informativa**: Governança, padronização de tags e convenções de código.
- **⚙️ Recomendações de Refatoração e Boas Práticas IaC**:
  - Sugestões para substituição de valores fixos por `variable`, `locals` e `data sources` dinâmicos.
  - Padrões de nomenclatura e tagueamento obrigatório para alocação de custos e rastreabilidade.
  - Proposta de código final corrigido pronto para aplicação.
- **🎨 Interface de Terminal de Alto Nível (Rich)**:
  - Tabela detalhada de arquivos analisados (tamanho, quantidade de linhas, status).
  - Indicador animado de progresso (*spinner*) durante a análise com a IA.
  - Painéis de relatório com destaque para Markdown e métricas finais de execução.
- **💾 Exportação Automatizada**:
  - Possibilidade de exportar o relatório para arquivos Markdown (`.md`) para documentação ou anexação em *Pull Requests*.

---

## 🛠️ Tecnologias Utilizadas

| Componente | Tecnologia | Finalidade |
| :--- | :--- | :--- |
| **Linguagem** | `Python 3.10+` | Linguagem principal com tipagem estática (*Type Hints*) |
| **Framework LLM** | `LangChain` & `LangChain-Google-GenAI` | Orquestração de prompts, cadeias e integração com LLM |
| **Modelo de IA** | `Google Gemini 2.5 Flash` | Processamento analítico de código e raciocínio DevSecOps |
| **Terminal UI** | `Rich` | Renderização visual de tabelas, painéis, spinners e Markdown |
| **Validação de Amb.** | `python-dotenv` | Carregamento seguro de chaves de API |
| **IaC Alvo** | `Terraform (HCL)` | Linguagem declarativa de infraestrutura para nuvem AWS |

---

## 📋 Pré-requisitos

1. **Python 3.10** ou superior instalado no sistema.
2. **Git** para clonagem do repositório.
3. Chave de API do **Google AI Studio** (obtenha gratuitamente em [aistudio.google.com](https://aistudio.google.com/)).

---

## ⚙️ Instalação e Configuração

### 1. Clonar o Repositório
```bash
git clone https://github.com/matheuzfz/terraform-ai-reviewer.git
cd terraform-ai-reviewer
```

### 2. Criar e Ativar o Ambiente Virtual

- **No Windows (PowerShell):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

- **No Linux / macOS (Bash/Zsh):**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Instalar as Dependências
```bash
pip install -r requirements.txt
```

### 4. Configurar a Chave de API
Copie o arquivo de exemplo `.env.example` para `.env` e insira sua chave:

- **No Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```

- **No Linux / macOS:**
  ```bash
  cp .env.example .env
  ```

Edite o arquivo `.env`:
```env
GOOGLE_API_KEY=AIzaSyD...sua_chave_real_aqui
```

---

## 💻 Como Utilizar

### Execução Básica
Por padrão, a CLI analisa todos os arquivos `.tf` presentes no diretório `terraform_samples/`:
```bash
python main.py
```

### Opções Avançadas e Argumentos da CLI

A ferramenta oferece flexibilidade total por meio de parâmetros de linha de comando:

```bash
# Analisar um diretório customizado de infraestrutura
python main.py --dir /caminho/para/meu-projeto-terraform

# Analisar um arquivo .tf específico
python main.py --file ./terraform_samples/main.tf

# Exportar o relatório de auditoria para um arquivo Markdown (.md)
python main.py --output ./relatorios/auditoria_aws.md

# Utilizar um modelo específico do Google Gemini
python main.py --model gemini-2.5-flash

# Ajustar a temperatura do modelo (0.0 para máxima precisão técnica)
python main.py --temperature 0.1

# Exibir o menu de ajuda com todas as opções
python main.py --help
```

---

## 🖥️ Exemplo Visual do Output no Terminal

Ao executar o comando `python main.py`, a interface do terminal renderiza uma saída interativa como no exemplo abaixo:

```text
╭────────────────────────────────────────────────────────────────────────────╮
│ 🛡️ TERRAFORM AI REVIEWER — AWS Security & IaC Auditor                      │
│ Análise estática inteligente, detecção de vulnerabilidades AWS e refatoração│
│ arquitetural com IA.                                                       │
╰────────────────────────────────────────────────────────────────────────────╯

                  📁 Arquivos Terraform Detectados em: terraform_samples
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━┓
┃ Índice ┃ Arquivo / Caminho Relat. ┃  Tamanho ┃  Linhas ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━┩
│   1    │ main.tf                  │  0.74 KB │      31 │
├────────┼──────────────────────────┼──────────┼─────────┤
│ Total  │ 1 arquivo(s)             │  0.74 KB │      31 │
└────────┴──────────────────────────┴──────────┴─────────┘

🔍 Analisando segurança e arquitetura AWS com gemini-2.5-flash... [concluído]

╭───────────────────── 📊 Relatório de Auditoria Concluído ────────────────────╮
│                                                                            │
│ # 🛡️ Relatório Técnico de Auditoria: Terraform (AWS)                       │
│                                                                            │
│ ## 1. 📋 Resumo da Infraestrutura Provisionada                            │
│ - aws_security_group (web_sg): Grupo de segurança para tráfego web/SSH.    │
│ - aws_instance (web_server): Instância EC2 t2.micro provisionada.          │
│                                                                            │
│ ## 2. 🚨 Avaliação de Riscos e Vulnerabilidades de Segurança               │
│                                                                            │
│ 🔴 CRÍTICA: Abertura Irrestrita da Porta 22 (SSH) para a Internet         │
│ - Recurso Afetado: aws_security_group.web_sg                               │
│ - Risco: A regra 0.0.0.0/0 expõe o SSH a ataques de força bruta.           │
│ - Correção: Restringir cidr_blocks para IPs confiáveis ou usar SSM.        │
│                                                                            │
│ 🟠 ALTA: Ausência de IMDSv2 e Criptografia em Disco na Instância EC2       │
│ - Recurso Afetado: aws_instance.web_server                                 │
│ - Risco: Vulnerabilidade a ataques de SSRF para roubo de credenciais IAM.  │
│ - Correção: Configurar metadata_options com http_tokens = "required".      │
│                                                                            │
│ 🔵 BAIXA: AMI Hardcoded e Ausência de Tags de Governança                   │
│ - Correção: Utilizar data "aws_ami" dinâmico e mapear tags de ambiente.   │
│                                                                            │
│ ## 4. 💡 Código Terraform Recomendado (Versão Corrigida)                   │
│ ```hcl                                                                     │
│ provider "aws" {                                                           │
│   region = var.aws_region                                                  │
│ }                                                                          │
│ # Código completo com variáveis, tags e configurações seguras...           │
│ ```                                                                        │
╰────────────────────────────────────────────────────────────────────────────╯

╭─────────────── Resumo da Execução ───────────────╮
│ ⏱️  Tempo de Análise:    3.42 segundos            │
│ 🤖 Modelo Utilizado:    gemini-2.5-flash         │
│ 📄 Arquivos Analisados: 1                        │
│ 🛡️  Frameworks:          AWS Well-Architected     │
╰──────────────────────────────────────────────────╯
```

---

## 📁 Estrutura do Projeto

```text
terraform-ai-reviewer/
├── .env.example             # Modelo de configuração de variáveis de ambiente
├── .gitignore               # Arquivos ignorados pelo controle de versão
├── check_models.py          # Script utilitário para listar modelos disponíveis na API
├── main.py                  # CLI principal (Leitura, LangChain, Gemini e Rich UI)
├── requirements.txt         # Dependências do projeto Python
├── README.md                # Documentação técnica do projeto
└── terraform_samples/       # Diretório de códigos Terraform para teste
    └── main.tf              # Exemplo de código com vulnerabilidades intencionais
```

---

## 🛡️ Pilares de Segurança & Boas Práticas Avaliados

| Domínio | Regras e Verificações Avaliadas |
| :--- | :--- |
| **Network Security** | Ingress 0.0.0.0/0 em portas críticas (22, 3389, 3306, 5432), regras de Egress, VPC Flow Logs |
| **Identity & Access (IAM)** | Políticas com privilégios excessivos (`*`), credenciais hardcoded, perfis de instância |
| **Data Protection** | Criptografia em repouso (KMS, EBS, S3, RDS), bloqueio de acesso público a buckets S3 |
| **Compute & Workloads** | Enforcement de IMDSv2 (`http_tokens = "required"`), EBS volumetype otimizado, instâncias privadas |
| **IaC Best Practices** | Uso de `variables.tf`, `locals`, `data sources` dinâmicos de AMIs e padronização de tags |

---

## 🤝 Contribuição

Contribuições são muito bem-vindas! Para contribuir:
1. Faça um **Fork** do projeto.
2. Crie uma branch para sua funcionalidade (`git checkout -b feature/minha-melhoria`).
3. Faça commit das suas alterações (`git commit -m 'feat: adiciona nova regra de auditoria'`).
4. Envie para o branch principal (`git push origin feature/minha-melhoria`).
5. Abra um **Pull Request**.

---

## 📄 Licença

Este projeto está distribuído sob a licença **MIT**. Consulte o arquivo `LICENSE` para obter mais informações.