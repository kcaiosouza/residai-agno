"""
Exemplo de agente usando S3 para armazenar documentos
Use este código quando quiser migrar seus documentos para S3
"""

from agno.agent import Agent
from agno.models.aws import AwsBedrock
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase
from agno.vectordb.lancedb import LanceDb, SearchType
from agno.embedder.openai import OpenAIEmbedder
import boto3
import os


def upload_to_s3(local_path: str, bucket_name: str, s3_prefix: str = "documents/"):
    """
    Faz upload de arquivos locais para S3
    
    Args:
        local_path: Caminho local da pasta com documentos
        bucket_name: Nome do bucket S3
        s3_prefix: Prefixo (pasta) no S3
    
    Returns:
        Lista de URLs dos arquivos no S3
    """
    s3_client = boto3.client('s3')
    urls = []
    
    for filename in os.listdir(local_path):
        filepath = os.path.join(local_path, filename)
        
        if os.path.isfile(filepath):
            s3_key = f"{s3_prefix}{filename}"
            
            print(f"Uploading {filename} para s3://{bucket_name}/{s3_key}")
            s3_client.upload_file(filepath, bucket_name, s3_key)
            
            # Gerar URL público (se o bucket permitir) ou URL pré-assinado
            url = f"https://{bucket_name}.s3.amazonaws.com/{s3_key}"
            urls.append(url)
    
    return urls


def create_agent_with_s3(bucket_name: str, s3_prefix: str = "documents/"):
    """
    Cria um agente que lê documentos do S3
    
    Args:
        bucket_name: Nome do bucket S3
        s3_prefix: Prefixo (pasta) no S3 onde estão os documentos
    """
    
    # Modelo AWS Bedrock
    model = AwsBedrock(
        id="anthropic.claude-3-5-sonnet-20241022-v2:0",
    )
    
    # Listar PDFs no S3
    s3_client = boto3.client('s3')
    response = s3_client.list_objects_v2(
        Bucket=bucket_name,
        Prefix=s3_prefix
    )
    
    # Gerar URLs dos PDFs
    pdf_urls = []
    if 'Contents' in response:
        for obj in response['Contents']:
            key = obj['Key']
            if key.lower().endswith('.pdf'):
                url = f"https://{bucket_name}.s3.amazonaws.com/{key}"
                pdf_urls.append(url)
    
    print(f"Encontrados {len(pdf_urls)} PDFs no S3")
    
    # Knowledge base com PDFs do S3
    knowledge_base = PDFUrlKnowledgeBase(
        urls=pdf_urls,
        vector_db=LanceDb(
            uri="./data/lancedb",
            table_name="s3_documents",
            search_type=SearchType.hybrid,
            embedder=OpenAIEmbedder(
                model="text-embedding-3-small",
                dimensions=1536
            ),
        ),
    )
    
    # Criar agente
    agent = Agent(
        name="Assistente S3",
        model=model,
        knowledge=knowledge_base,
        instructions=[
            "Você é um assistente especializado em responder perguntas sobre documentos.",
            "Sempre busque informações na sua base de conhecimento antes de responder.",
            "Se não encontrar informações relevantes nos documentos, informe ao usuário.",
        ],
        search_knowledge=True,
        show_tool_calls=True,
        markdown=True,
    )
    
    return agent


def main():
    """Exemplo de uso com S3"""
    
    # Configurações
    BUCKET_NAME = "meu-bucket-documentos"  # Mude para seu bucket
    S3_PREFIX = "documents/"
    LOCAL_DOCS_PATH = "./documents"
    
    # Opção 1: Upload de documentos locais para S3
    if os.path.exists(LOCAL_DOCS_PATH):
        print("\n=== Upload para S3 ===")
        upload_choice = input("Deseja fazer upload dos documentos locais para S3? (s/n): ")
        
        if upload_choice.lower() == 's':
            urls = upload_to_s3(LOCAL_DOCS_PATH, BUCKET_NAME, S3_PREFIX)
            print(f"\n✓ {len(urls)} arquivos enviados para S3")
    
    # Opção 2: Criar agente com documentos do S3
    print("\n=== Criando agente com documentos do S3 ===")
    agent = create_agent_with_s3(BUCKET_NAME, S3_PREFIX)
    
    # Carregar knowledge base
    print("\nCarregando knowledge base...")
    if agent.knowledge is not None:
        agent.knowledge.load(recreate=False)
        print("✓ Knowledge base carregado!")
    
    # Loop de conversação
    print("\n" + "="*60)
    print("Agente S3 pronto! (digite 'sair' para encerrar)")
    print("="*60 + "\n")
    
    while True:
        try:
            question = input("\n🤔 Você: ").strip()
            
            if not question:
                continue
                
            if question.lower() in ["sair", "exit", "quit"]:
                print("\n👋 Até logo!")
                break
            
            print("\n🤖 Assistente:")
            agent.print_response(question)
            
        except KeyboardInterrupt:
            print("\n\n👋 Até logo!")
            break
        except Exception as e:
            print(f"\n❌ Erro: {e}")


if __name__ == "__main__":
    main()
