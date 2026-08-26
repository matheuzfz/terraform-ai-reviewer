"""Terraform AI Reviewer - Auditoria de Segurança e Boas Práticas IaC para AWS.

CLI desenvolvida em Python que utiliza LangChain e modelos Google Gemini para
realizar análise estática e revisão de arquitetura de códigos Terraform (.tf).
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from rich import box
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

# Carrega variáveis de ambiente a partir do arquivo .env
load_dotenv()


def _configurar_ambiente_windows() -> None:
    """Garante suporte adequado a UTF-8 e emojis no console Windows (PowerShell / CMD)."""
    if sys.platform == "win32":
        try:
            if sys.stdout and hasattr(sys.stdout, "reconfigure"):
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            if sys.stderr and hasattr(sys.stderr, "reconfigure"):
                sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


@dataclass
class ArquivoTerraformInfo:
    """Estrutura de dados que armazena metadados de um arquivo Terraform."""

    caminho: Path
    caminho_relativo: str
    tamanho_bytes: int
    total_linhas: int
    conteudo: str


class TerraformAIReviewer:
    """Classe principal responsável pela orquestração do fluxo de auditoria."""

    PROMPT_SISTEMA: str = """
Você é um Arquiteto Cloud Sênior e Especialista em DevSecOps com vasta experiência em AWS e Terraform (HCL).
Sua missão é realizar um Code Review e Auditoria de Segurança aprofundada no código Terraform fornecido a seguir.

Considere as diretrizes do **AWS Well-Architected Framework** (especialmente os pilares de Segurança, Confiabilidade e Otimização de Custos) e as recomendações do **CIS AWS Foundations Benchmark**.

Estruture sua resposta estritamente no seguinte formato Markdown:

# 🛡️ Relatório Técnico de Auditoria: Terraform (AWS)

## 1. 📋 Resumo da Infraestrutura Provisionada
- Liste sucintamente os recursos AWS identificados (ex: `aws_instance`, `aws_security_group`, `aws_s3_bucket`, etc.).
- Descreva brevemente o propósito aparente da arquitetura proposta.

## 2. 🚨 Avaliação de Riscos e Vulnerabilidades de Segurança
Classifique cada apontamento encontrado de acordo com o nível de severidade:
- 🔴 **CRÍTICA**: Acesso público irrestrito a portas administrativas (ex: 22/SSH, 3389/RDP via `0.0.0.0/0`), credenciais/segredos hardcoded, buckets S3 públicos sem controle de acesso, falta de criptografia em dados sensíveis.
- 🟠 **ALTA**: Ausência de IMDSv2 em EC2 (`http_tokens = "required"`), falta de criptografia em repouso (EBS, RDS, S3), regras de egress excessivamente permissivas, Security Groups com portas de banco de dados (ex: 3306, 5432) expostas.
- 🟡 **MÉDIA**: Falta de retenção de backups, ausência de logs de fluxo (VPC Flow Logs) ou CloudTrail, ausência de proteção contra exclusão acidental (`prevent_destroy` ou `deletion_protection`).
- 🔵 **BAIXA / INFORMATIVA**: Ausência de tags padronizadas de governança (ex: Environment, Project, Owner, CostCenter), dependências implícitas não documentadas.

Para cada vulnerabilidade, informe:
- **Recurso Afetado**: Nome do bloco de recurso e arquivo.
- **Descrição do Risco**: Impacto técnico e de negócio.
- **Severidade**: (🔴 Crítica | 🟠 Alta | 🟡 Média | 🔵 Baixa)
- **Correção Recomendada (HCL)**: Snippet de código Terraform corrigido.

## 3. ⚙️ Oportunidades de Refatoração e Boas Práticas IaC
- **Parametrização**: Substituição de valores literais/hardcoded (ex: AMIs, tipos de instância, nomes de recursos) por `variables` ou `locals`.
- **Data Sources**: Uso de `data` sources dinâmicos (ex: busca dinâmica da AMI oficial mais recente via `data "aws_ami"`).
- **Modularização e Reusabilidade**: Sugestões de componentização em módulos Terraform.
- **Padrão de Nomenclatura e Tags**: Aplicação de tags consistentes para alocação de custos e rastreabilidade.

## 4. 💡 Código Terraform Recomendado (Versão Corrigida e Refatorada)
Apresente a versão completa e segura do código Terraform corrigido com todas as mitigações e boas práticas aplicadas.

---
Código Terraform para análise:
{terraform_code}
"""

    def __init__(
        self,
        modelo: str = "gemini-2.5-flash",
        temperatura: float = 0.2,
        console: Console | None = None,
    ) -> None:
        """Inicializa o auditor com os parâmetros de modelo e visualização."""
        self.modelo: str = modelo
        self.temperatura: float = temperatura
        self.console: Console = console or Console()
        self._llm: ChatGoogleGenerativeAI | None = None

    def validar_credenciais(self) -> str:
        """Valida a presença da chave da API do Google nas variáveis de ambiente.

        Returns:
            str: Chave de API validada.

        Raises:
            EnvironmentError: Caso a variável GOOGLE_API_KEY não esteja configurada.
        """
        api_key: str | None = os.environ.get("GOOGLE_API_KEY")
        if not api_key or not api_key.strip():
            raise EnvironmentError(
                "A variável de ambiente GOOGLE_API_KEY não foi encontrada ou está vazia.\n"
                "Por favor, configure sua chave no arquivo .env ou defina a variável no terminal."
            )
        return api_key.strip()

    def inicializar_llm(self) -> ChatGoogleGenerativeAI:
        """Inicializa e retorna o cliente LLM do Google Gemini via LangChain."""
        if self._llm is None:
            self.validar_credenciais()
            self._llm = ChatGoogleGenerativeAI(
                model=self.modelo,
                temperature=self.temperatura,
                max_retries=3,
            )
        return self._llm

    def coletar_arquivos_terraform(
        self, caminho_alvo: Path
    ) -> list[ArquivoTerraformInfo]:
        """Varre o caminho especificado (diretório ou arquivo único) coletando arquivos .tf.

        Args:
            caminho_alvo (Path): Caminho do diretório ou arquivo a ser analisado.

        Returns:
            list[ArquivoTerraformInfo]: Lista de metadados dos arquivos .tf encontrados.

        Raises:
            FileNotFoundError: Caso o caminho alvo não exista.
        """
        if not caminho_alvo.exists():
            raise FileNotFoundError(
                f"O caminho informado '{caminho_alvo}' não existe no sistema de arquivos."
            )

        arquivos_coletados: list[ArquivoTerraformInfo] = []

        if caminho_alvo.is_file():
            if caminho_alvo.suffix.lower() == ".tf":
                info = self._ler_arquivo_tf(
                    caminho_alvo, caminho_base=caminho_alvo.parent
                )
                if info:
                    arquivos_coletados.append(info)
        elif caminho_alvo.is_dir():
            for arquivo in sorted(caminho_alvo.rglob("*.tf")):
                if arquivo.is_file():
                    info = self._ler_arquivo_tf(arquivo, caminho_base=caminho_alvo)
                    if info:
                        arquivos_coletados.append(info)

        return arquivos_coletados

    def _ler_arquivo_tf(
        self, caminho: Path, caminho_base: Path
    ) -> ArquivoTerraformInfo | None:
        """Lê um arquivo individual de forma segura tratando encodings comuns."""
        try:
            conteudo = caminho.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            try:
                conteudo = caminho.read_text(encoding="latin-1")
            except Exception as e:
                self.console.print(
                    f"[yellow]Aviso: Falha ao ler arquivo {caminho.name}: {e}[/yellow]"
                )
                return None

        try:
            caminho_rel = str(caminho.relative_to(caminho_base))
        except ValueError:
            caminho_rel = caminho.name

        total_linhas = len(conteudo.splitlines())
        tamanho_bytes = caminho.stat().st_size

        return ArquivoTerraformInfo(
            caminho=caminho,
            caminho_relativo=caminho_rel,
            tamanho_bytes=tamanho_bytes,
            total_linhas=total_linhas,
            conteudo=conteudo,
        )

    def consolidar_codigo_terraform(
        self, lista_arquivos: list[ArquivoTerraformInfo]
    ) -> str:
        """Consolida os arquivos Terraform em uma string formatada com demarcadores."""
        blocos: list[str] = []
        for arq in lista_arquivos:
            bloco = (
                f"\n{'='*50}\n"
                f"ARQUIVO: {arq.caminho_relativo}\n"
                f"{'='*50}\n"
                f"{arq.conteudo}\n"
            )
            blocos.append(bloco)
        return "".join(blocos)

    def executar_revisao(self, codigo_terraform: str) -> str:
        """Envia o código compilado ao LLM via LangChain e retorna o relatório gerado.

        Args:
            codigo_terraform (str): Código HCL consolidado para análise.

        Returns:
            str: Conteúdo do relatório em Markdown retornado pelo modelo.
        """
        llm = self.inicializar_llm()
        prompt = PromptTemplate(
            input_variables=["terraform_code"],
            template=self.PROMPT_SISTEMA,
        )
        chain = prompt | llm
        resposta = chain.invoke({"terraform_code": codigo_terraform})

        conteudo_resposta = getattr(resposta, "content", str(resposta))
        if isinstance(conteudo_resposta, list):
            return "\n".join(str(bloco) for bloco in conteudo_resposta)
        return str(conteudo_resposta)


class InterfaceVisual:
    """Componente de renderização visual e interface de terminal usando Rich."""

    def __init__(self, console: Console | None = None) -> None:
        """Inicializa a interface visual."""
        self.console: Console = console or Console(legacy_windows=False)

    def exibir_banner(self) -> None:
        """Exibe o banner e apresentação visual da ferramenta."""
        conteudo_banner = (
            "[bold cyan]TERRAFORM AI REVIEWER[/bold cyan] [bold white]— AWS Security & IaC Auditor[/bold white]\n"
            "[dim]Análise estática inteligente, detecção de vulnerabilidades AWS e refatoração arquitetural com IA.[/dim]"
        )
        painel = Panel(
            conteudo_banner,
            title="[bold cyan]🛡️ DEVSECOPS & CLOUD ARCHITECTURE[/bold cyan]",
            border_style="cyan",
            box=box.ROUNDED,
            padding=(1, 2),
        )
        self.console.print()
        self.console.print(painel)
        self.console.print()

    def exibir_tabela_arquivos(
        self, arquivos: list[ArquivoTerraformInfo], origem: Path
    ) -> None:
        """Renderiza uma tabela formatada com os arquivos Terraform identificados."""
        tabela = Table(
            title=f"📁 Arquivos Terraform Detectados em: [bold yellow]{origem}[/bold yellow]",
            box=box.ROUNDED,
            header_style="bold magenta",
            border_style="dim white",
        )

        tabela.add_column("Índice", justify="center", style="cyan", no_wrap=True)
        tabela.add_column("Arquivo / Caminho Relativo", style="white")
        tabela.add_column("Tamanho", justify="right", style="green")
        tabela.add_column("Linhas", justify="right", style="blue")

        total_bytes = 0
        total_linhas = 0

        for idx, arq in enumerate(arquivos, start=1):
            tamanho_kb = f"{arq.tamanho_bytes / 1024:.2f} KB"
            tabela.add_row(
                str(idx),
                arq.caminho_relativo,
                tamanho_kb,
                f"{arq.total_linhas:,}",
            )
            total_bytes += arq.tamanho_bytes
            total_linhas += arq.total_linhas

        tabela.add_section()
        tabela.add_row(
            "[bold]Total[/bold]",
            f"[bold]{len(arquivos)} arquivo(s)[/bold]",
            f"[bold]{total_bytes / 1024:.2f} KB[/bold]",
            f"[bold]{total_linhas:,} linhas[/bold]",
            style="bold white",
        )

        self.console.print(tabela)
        self.console.print()

    def exibir_painel_erro(self, titulo: str, mensagem: str) -> None:
        """Exibe um painel de erro visualmente destacado."""
        painel = Panel(
            f"[bold red]Erro: {titulo}[/bold red]\n\n{mensagem}",
            border_style="red",
            box=box.ROUNDED,
            padding=(1, 2),
        )
        self.console.print()
        self.console.print(painel)
        self.console.print()

    def exibir_painel_aviso(self, titulo: str, mensagem: str) -> None:
        """Exibe um painel de aviso visualmente destacado."""
        painel = Panel(
            f"[bold yellow]Aviso: {titulo}[/bold yellow]\n\n{mensagem}",
            border_style="yellow",
            box=box.ROUNDED,
            padding=(1, 2),
        )
        self.console.print()
        self.console.print(painel)
        self.console.print()

    def exibir_relatorio(
        self,
        relatorio_markdown: str,
        tempo_execucao: float,
        modelo: str,
        total_arquivos: int,
    ) -> None:
        """Renderiza o relatório de auditoria com destaque de Markdown e painel de métricas."""
        markdown_obj = Markdown(relatorio_markdown)

        painel_relatorio = Panel(
            markdown_obj,
            title="[bold green]📊 Relatório de Auditoria Concluído[/bold green]",
            subtitle="[dim]Auditoria automatizada por Google Gemini & LangChain[/dim]",
            border_style="green",
            box=box.ROUNDED,
            padding=(1, 2),
        )

        self.console.print()
        self.console.print(painel_relatorio)
        self.console.print()

        # Painel de Métricas de Execução
        tabela_metricas = Table.grid(padding=(0, 2))
        tabela_metricas.add_column(style="bold cyan")
        tabela_metricas.add_column(style="white")

        tabela_metricas.add_row(
            "⏱️  Tempo de Análise:", f"{tempo_execucao:.2f} segundos"
        )
        tabela_metricas.add_row("🤖 Modelo Utilizado:", modelo)
        tabela_metricas.add_row("📄 Arquivos Analisados:", f"{total_arquivos}")
        tabela_metricas.add_row(
            "🛡️  Frameworks:", "AWS Well-Architected & CIS Benchmark"
        )

        painel_metricas = Panel(
            tabela_metricas,
            title="[bold cyan]Resumo da Execução[/bold cyan]",
            border_style="cyan",
            box=box.ROUNDED,
            padding=(0, 1),
        )
        self.console.print(painel_metricas)
        self.console.print()


def criar_argument_parser() -> argparse.ArgumentParser:
    """Configura e retorna o analisador de argumentos de linha de comando."""
    parser = argparse.ArgumentParser(
        description="Terraform AI Reviewer - Auditoria de Segurança e Melhores Práticas IaC para AWS.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "-d",
        "--dir",
        dest="diretorio",
        type=str,
        default="terraform_samples",
        help="Caminho do diretório contendo os arquivos .tf a serem analisados.",
    )

    parser.add_argument(
        "-f",
        "--file",
        dest="arquivo",
        type=str,
        default=None,
        help="Caminho de um arquivo .tf específico para análise isolada (tem precedência sobre --dir).",
    )

    parser.add_argument(
        "-m",
        "--model",
        dest="modelo",
        type=str,
        default="gemini-2.5-flash",
        help="Identificador do modelo Google Gemini a ser utilizado.",
    )

    parser.add_argument(
        "-t",
        "--temperature",
        dest="temperatura",
        type=float,
        default=0.2,
        help="Temperatura de amostragem do modelo (0.0 mais determinístico a 1.0 mais criativo).",
    )

    parser.add_argument(
        "-o",
        "--output",
        dest="arquivo_saida",
        type=str,
        default=None,
        help="Caminho opcional para exportar o relatório de auditoria em formato Markdown (.md).",
    )

    return parser


def salvar_relatorio_arquivo(
    caminho_saida: Path, relatorio: str, console: Console
) -> None:
    """Salva o relatório Markdown gerado em arquivo com tratamento de erros."""
    try:
        caminho_saida.parent.mkdir(parents=True, exist_ok=True)
        caminho_saida.write_text(relatorio, encoding="utf-8")
        console.print(
            f"[bold green]💾 Relatório salvo com sucesso em:[/bold green] [underline]{caminho_saida}[/underline]\n"
        )
    except Exception as e:
        console.print(
            f"[bold red]❌ Erro ao salvar arquivo de saída '{caminho_saida}':[/bold red] {e}\n"
        )


def main() -> None:
    """Função principal de entrada da CLI."""
    _configurar_ambiente_windows()

    parser = criar_argument_parser()
    args = parser.parse_args()

    console = Console(legacy_windows=False)
    ui = InterfaceVisual(console=console)

    ui.exibir_banner()

    # Define o caminho de origem (arquivo individual ou diretório)
    if args.arquivo:
        caminho_alvo = Path(args.arquivo)
    else:
        caminho_alvo = Path(args.diretorio)

    reviewer = TerraformAIReviewer(
        modelo=args.modelo,
        temperatura=args.temperatura,
        console=console,
    )

    # 1. Validação de Credenciais
    try:
        reviewer.validar_credenciais()
    except EnvironmentError as err:
        ui.exibir_painel_erro("Credenciais Não Configuradas", str(err))
        sys.exit(1)

    # 2. Coleta e Validação dos Arquivos Terraform
    try:
        arquivos = reviewer.coletar_arquivos_terraform(caminho_alvo)
    except FileNotFoundError as err:
        ui.exibir_painel_erro("Caminho Não Encontrado", str(err))
        sys.exit(1)
    except Exception as err:
        ui.exibir_painel_erro(
            "Erro na Leitura dos Arquivos", f"Ocorreu uma falha inesperada: {err}"
        )
        sys.exit(1)

    if not arquivos:
        msg_aviso = (
            f"Nenhum arquivo de código Terraform (.tf) foi localizado em:\n"
            f"[bold]{caminho_alvo.resolve()}[/bold]\n\n"
            f"Adicione arquivos [cyan].tf[/cyan] na pasta ou especifique outro caminho usando a flag [green]--dir[/green] ou [green]--file[/green]."
        )
        ui.exibir_painel_aviso("Nenhum Arquivo Terraform Encontrado", msg_aviso)
        sys.exit(0)

    # 3. Exibição dos Arquivos Coletados
    ui.exibir_tabela_arquivos(arquivos, caminho_alvo)

    # 4. Consolidação do Código
    codigo_consolidado = reviewer.consolidar_codigo_terraform(arquivos)

    if not codigo_consolidado.strip():
        ui.exibir_painel_aviso(
            "Arquivos Vazios",
            "Os arquivos .tf localizados estão vazios. Nada a ser analisado.",
        )
        sys.exit(0)

    # 5. Execução do LangChain / Gemini com Spinner Animado
    inicio_tempo = time.time()
    relatorio: str = ""

    try:
        with console.status(
            f"[bold cyan]🔍 Analisando segurança e arquitetura AWS com [yellow]{args.modelo}[/yellow]...[/bold cyan]",
            spinner="dots",
        ):
            relatorio = reviewer.executar_revisao(codigo_consolidado)
    except Exception as err:
        mensagem_erro = (
            f"Falha durante a comunicação com a API do Google Gemini / LangChain:\n\n"
            f"[red]{err!s}[/red]\n\n"
            f"[dim]Dica: Verifique se sua GOOGLE_API_KEY é válida e se o modelo '{args.modelo}' está ativo em sua cota.[/dim]"
        )
        ui.exibir_painel_erro("Erro na Execução da IA", mensagem_erro)
        sys.exit(1)

    tempo_decorrido = time.time() - inicio_tempo

    # 6. Renderização do Relatório no Terminal
    ui.exibir_relatorio(
        relatorio_markdown=relatorio,
        tempo_execucao=tempo_decorrido,
        modelo=args.modelo,
        total_arquivos=len(arquivos),
    )

    # 7. Exportação opcional para arquivo Markdown
    if args.arquivo_saida:
        salvar_relatorio_arquivo(Path(args.arquivo_saida), relatorio, console)


if __name__ == "__main__":
    main()
