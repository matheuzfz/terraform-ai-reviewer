"""Script utilitário para listar modelos disponíveis no Google Gemini.

Consulta os modelos compatíveis com a chave GOOGLE_API_KEY configurada.
"""

from __future__ import annotations

import os
import sys
from typing import Any

import requests
from dotenv import load_dotenv
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# Carrega variáveis de ambiente
load_dotenv()


def _configurar_ambiente_windows() -> None:
    """Garante suporte adequado a UTF-8 no console Windows."""
    if sys.platform == "win32":
        try:
            if sys.stdout and hasattr(sys.stdout, "reconfigure"):
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            if sys.stderr and hasattr(sys.stderr, "reconfigure"):
                sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def listar_modelos_gemini(api_key: str | None = None) -> None:
    """Consulta a API do Google Generative Language e exibe os modelos disponíveis.

    Args:
        api_key (str | None): Chave de API do Google Gemini.
    """
    _configurar_ambiente_windows()
    console = Console(legacy_windows=False)
    chave: str | None = api_key or os.environ.get("GOOGLE_API_KEY")

    if not chave or not chave.strip():
        painel_erro = Panel(
            "[bold red]Erro: GOOGLE_API_KEY não configurada[/bold red]\n\n"
            "Defina a variável no arquivo .env ou no terminal.",
            border_style="red",
            box=box.ROUNDED,
        )
        console.print(painel_erro)
        return

    url: str = f"https://generativelanguage.googleapis.com/v1beta/models?key={chave}"

    try:
        with console.status(
            "[bold cyan]Consultando modelos disponíveis no Google Gemini...[/bold cyan]",
            spinner="dots",
        ):
            response = requests.get(url, timeout=15)

        if response.status_code == 200:
            dados: dict[str, Any] = response.json()
            modelos: list[dict[str, Any]] = dados.get("models", [])

            tabela = Table(
                title="🤖 Modelos Disponíveis no Google Gemini",
                box=box.ROUNDED,
                header_style="bold magenta",
            )
            tabela.add_column("Nome do Modelo", style="cyan", no_wrap=True)
            tabela.add_column("Versão", style="green")
            tabela.add_column("Descrição", style="white")

            for m in modelos:
                nome_limpo: str = m.get("name", "").replace("models/", "")
                versao: str = m.get("version", "v1beta")
                descricao: str = m.get("description", "N/A")
                tabela.add_row(nome_limpo, versao, descricao)

            console.print()
            console.print(tabela)
            console.print()
        else:
            painel_erro = Panel(
                f"[bold red]Erro na Consulta (Status {response.status_code}):[/bold red]\n\n{response.text}",
                border_style="red",
                box=box.ROUNDED,
            )
            console.print(painel_erro)

    except requests.RequestException as e:
        painel_erro = Panel(
            f"[bold red]Falha de Conexão com a API:[/bold red]\n\n{e}",
            border_style="red",
            box=box.ROUNDED,
        )
        console.print(painel_erro)


if __name__ == "__main__":
    listar_modelos_gemini()
