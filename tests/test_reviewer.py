"""Testes automatizados unitários para o Terraform AI Reviewer."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest
from rich.console import Console

from main import (
    ArquivoTerraformInfo,
    TerraformAIReviewer,
    criar_argument_parser,
)


class TestArgumentParser:
    """Testes para o parser de argumentos da CLI."""

    def test_argumentos_padrao(self) -> None:
        """Verifica se os valores padrão do parser estão corretos."""
        parser = criar_argument_parser()
        args = parser.parse_args([])

        assert args.diretorio == "terraform_samples"
        assert args.arquivo is None
        assert args.modelo == "gemini-2.5-flash"
        assert args.temperatura == 0.2
        assert args.arquivo_saida is None

    def test_argumentos_personalizados(self) -> None:
        """Verifica se os argumentos customizados são lidos corretamente."""
        parser = criar_argument_parser()
        args = parser.parse_args(
            [
                "--dir",
                "custom_dir",
                "--model",
                "gemini-2.0-flash",
                "--temperature",
                "0.7",
                "--output",
                "relatorio.md",
            ]
        )

        assert args.diretorio == "custom_dir"
        assert args.modelo == "gemini-2.0-flash"
        assert args.temperatura == 0.7
        assert args.arquivo_saida == "relatorio.md"


class TestArquivoTerraformInfo:
    """Testes para a dataclass de informações do arquivo Terraform."""

    def test_criacao_dataclass(self, tmp_path: Path) -> None:
        """Valida a instanciação e integridade dos atributos."""
        arquivo = tmp_path / "main.tf"
        arquivo.write_text('resource "aws_s3_bucket" "b" {}\n', encoding="utf-8")

        info = ArquivoTerraformInfo(
            caminho=arquivo,
            caminho_relativo="main.tf",
            tamanho_bytes=arquivo.stat().st_size,
            total_linhas=1,
            conteudo=arquivo.read_text(encoding="utf-8"),
        )

        assert info.caminho_relativo == "main.tf"
        assert info.total_linhas == 1
        assert "aws_s3_bucket" in info.conteudo


class TestTerraformAIReviewer:
    """Testes para a classe principal TerraformAIReviewer."""

    def test_inicializacao_padrao(self) -> None:
        """Verifica a inicialização da classe com valores padrão."""
        reviewer = TerraformAIReviewer()
        assert reviewer.modelo == "gemini-2.5-flash"
        assert reviewer.temperatura == 0.2
        assert isinstance(reviewer.console, Console)

    def test_validar_credenciais_ausentes(self) -> None:
        """Garante que erro seja lançado se GOOGLE_API_KEY estiver ausente."""
        reviewer = TerraformAIReviewer()
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(EnvironmentError):
                reviewer.validar_credenciais()

    def test_validar_credenciais_presentes(self) -> None:
        """Valida leitura correta de GOOGLE_API_KEY quando configurada."""
        reviewer = TerraformAIReviewer()
        with patch.dict(os.environ, {"GOOGLE_API_KEY": "dummy-test-key-123"}):
            chave = reviewer.validar_credenciais()
            assert chave == "dummy-test-key-123"

    def test_coletar_arquivos_diretorio(self, tmp_path: Path) -> None:
        """Testa a coleta recursiva de arquivos .tf em um diretório."""
        tf1 = tmp_path / "main.tf"
        tf1.write_text('resource "aws_instance" "web" {}\n', encoding="utf-8")

        sub = tmp_path / "modules"
        sub.mkdir()
        tf2 = sub / "vpc.tf"
        tf2.write_text('resource "aws_vpc" "main" {}\n', encoding="utf-8")

        # Arquivo não .tf que deve ser ignorado
        txt = tmp_path / "readme.txt"
        txt.write_text("Ignorar este arquivo", encoding="utf-8")

        reviewer = TerraformAIReviewer()
        arquivos = reviewer.coletar_arquivos_terraform(tmp_path)

        assert len(arquivos) == 2
        nomes_coletados = [arq.caminho.name for arq in arquivos]
        assert "main.tf" in nomes_coletados
        assert "vpc.tf" in nomes_coletados
        assert "readme.txt" not in nomes_coletados

    def test_coletar_arquivo_inexistente(self, tmp_path: Path) -> None:
        """Verifica se FileNotFoundError é levantado para caminhos inválidos."""
        reviewer = TerraformAIReviewer()
        caminho_invalido = tmp_path / "nao_existe"
        with pytest.raises(FileNotFoundError):
            reviewer.coletar_arquivos_terraform(caminho_invalido)

    def test_consolidar_codigo_terraform(self, tmp_path: Path) -> None:
        """Testa se a consolidação de arquivos gera os demarcadores esperados."""
        tf = tmp_path / "main.tf"
        tf.write_text('resource "aws_s3_bucket" "b" {}\n', encoding="utf-8")

        info = ArquivoTerraformInfo(
            caminho=tf,
            caminho_relativo="main.tf",
            tamanho_bytes=tf.stat().st_size,
            total_linhas=1,
            conteudo=tf.read_text(encoding="utf-8"),
        )

        reviewer = TerraformAIReviewer()
        codigo_consolidado = reviewer.consolidar_codigo_terraform([info])

        assert "ARQUIVO: main.tf" in codigo_consolidado
        assert 'resource "aws_s3_bucket"' in codigo_consolidado
