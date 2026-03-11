import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

load_dotenv()

def ler_arquivos_terraform(diretorio: str) -> str:
    """Lê todos os arquivos .tf de um diretório e os concatena em uma string."""
    conteudo_total = ""
    for root, _, files in os.walk(diretorio):
        for file in files:
            if file.endswith(".tf"):
                caminho_arquivo = os.path.join(root, file)
                with open(caminho_arquivo, "r", encoding="utf-8") as f:
                    conteudo_total += f"\n\n--- Arquivo: {file} ---\n"
                    conteudo_total += f.read()
    return conteudo_total

def executar_agente():
    if not os.environ.get("GOOGLE_API_KEY"):
        raise ValueError("A variável GOOGLE_API_KEY não foi encontrada. Verifique o arquivo .env.")

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)

    template = """
    Você é um Arquiteto Cloud Sênior especializado em AWS e Terraform.
    Analise o código Terraform abaixo e forneça um relatório técnico estruturado e rigoroso.

    O relatório DEVE conter estritamente as seguintes seções:
    1. Resumo dos Recursos: Lista do que está sendo provisionado.
    2. Avaliação de Segurança e Falhas: Identifique portas expostas, permissões excessivas, credenciais hardcoded e erros de sintaxe.
    3. Oportunidades de Refatoração: Recomende uso de variáveis, data sources, módulos ou tags.

    Código a ser analisado:
    {terraform_code}

    Relatório Técnico:
    """
    prompt = PromptTemplate(input_variables=["terraform_code"], template=template)
    
    chain = prompt | llm

    caminho_samples = "terraform_samples"
    print(f"Lendo diretório '{caminho_samples}'...")
    codigo_tf = ler_arquivos_terraform(caminho_samples)

    if not codigo_tf.strip():
        print("Nenhum código Terraform encontrado para análise.")
        return

    print("Enviando código para análise do agente IA. Aguarde...\n")
    resposta = chain.invoke({"terraform_code": codigo_tf})
    
# Renderização visual com Rich
    console = Console()
    markdown_result = Markdown(resposta.content)
    painel = Panel(
        markdown_result, 
        title="[bold green]Relatório de Auditoria: Terraform[/bold green]", 
        border_style="green",
        expand=False
    )
    
    console.print() # Linha em branco para respiro visual
    console.print(painel)

if __name__ == "__main__":
    executar_agente()