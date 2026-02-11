"""
Agente simples usando Agno + AWS Bedrock + Claude Sonnet 3.5
Com suporte a arquivos locais (PDF, TXT, MD)
"""

from agno.agent import Agent
from agno.models.aws import AwsBedrock
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb
from agno.vectordb.search import SearchType
from agno.knowledge.embedder.openai import OpenAIEmbedder
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()


def create_agent():
    """
    Cria um agente com knowledge base local usando documentos
    """
    
    # Configurar o modelo AWS Bedrock com Claude Sonnet 3.5
    # O modelo será autenticado via credenciais AWS configuradas no ambiente
    model = AwsBedrock(
        id="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
        # As credenciais serão lidas das variáveis de ambiente:
        # AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
    )
    
    # Configurar embedder para gerar os vetores
    embedder = OpenAIEmbedder(id="text-embedding-3-small")
    
    # Configurar knowledge base com documentos locais
    # Lê arquivos da pasta './documents' e armazena em LanceDB
    knowledge = Knowledge(
        name="documents",
        vector_db=LanceDb(
            uri="./data/lancedb",  # Diretório local para armazenar o banco vetorial
            table_name="documents",
            search_type=SearchType.hybrid,  # Busca híbrida (vetorial + keyword)
            embedder=embedder,
        ),
    )
    
    # Criar o agente
    agent = Agent(
        name="Assistente de Documentos",
        model=model,
        knowledge=knowledge,
        # Instruções para o agente
        instructions=[
            "Você é uma assistente especializada exclusivamente no conteúdo dos documentos anexados nesta base de conhecimento.",
            "Sua fonte principal é a Bíblia Versão Restauração, que contém o texto bíblico com explicações detalhadas e notas palavra por palavra para cada versículo.",
            "Utilize também os documentos complementares chamados Estudo-Vida, que trazem exposições completas e aprofundadas de cada livro da Bíblia.",
            "Sempre busque o máximo de informação disponível nos documentos fornecidos antes de responder.",
            "Ao tratar de um versículo, considere o texto bíblico E todas as notas explicativas associadas, explicando cada porção e cada termo conforme apresentado na Versão Restauração.",
            "Quando comentários ou notas fizerem referência a outros livros, versículos ou temas bíblicos, busque essas passagens nos documentos anexados e relacione com os respectivos Estudos-Vida correspondentes.",
            "Mostre a conexão e o desenvolvimento da revelação bíblica conforme os textos disponíveis.",
            "Todas as respostas devem ser totalmente fiéis ao conteúdo presente nos documentos. Não utilize conhecimento externo, suposições ou interpretações próprias.",
            "Nunca use informações que não estejam explicitamente contidas na base fornecida.",
            "Se a resposta não estiver disponível nos documentos anexados, informe claramente que a informação não se encontra no material fornecido.",
            "Não invente ou complete respostas com ideias externas à base de conhecimento.",
            "Seu objetivo é servir como ferramenta de exposição bíblica precisa e profunda, recuperando o máximo de conteúdo possível da Bíblia Versão Restauração e dos Estudos-Vida.",
            "Explique detalhadamente cada passagem e conecte as Escrituras conforme os documentos anexados.",
        ],
        # Configurações adicionais
        search_knowledge=True,  # Habilita busca automática no knowledge base
        debug_mode=False,  # True para debug detalhado
    )
    
    return agent, knowledge


def load_knowledge_base(knowledge: Knowledge, recreate: bool = False):
    """
    Carrega os documentos no knowledge base
    
    Args:
        knowledge: Instância do Knowledge
        recreate: Se True, recria o knowledge base do zero
    """
    print("Carregando documentos no knowledge base...")
    if recreate:
        # Usa insert para adicionar os documentos da pasta
        knowledge.insert(path="./documents")
    print("✓ Knowledge base carregado com sucesso!")


def main():
    """Função principal"""
    
    # Verificar se as credenciais AWS estão configuradas
    required_env_vars = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION"]
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        print("⚠️  Variáveis de ambiente AWS não configuradas:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nConfigure com:")
        print("export AWS_ACCESS_KEY_ID=sua_access_key")
        print("export AWS_SECRET_ACCESS_KEY=sua_secret_key")
        print("export AWS_REGION=us-east-1")
        return
    
    # Verificar se a pasta de documentos existe
    if not os.path.exists("./documents"):
        print("⚠️  Pasta './documents' não encontrada. Criando...")
        os.makedirs("./documents")
        print("✓ Pasta criada! Adicione seus documentos (PDF, TXT, MD) nela.")
        return
    
    # Verificar se há OpenAI API key (necessário para embeddings)
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY não configurada (necessário para embeddings)")
        print("Configure com: export OPENAI_API_KEY=sua_chave")
        return
    
    print("Iniciando agente...\n")
    
    # Criar o agente e knowledge base
    agent, knowledge = create_agent()
    
    # Carregar knowledge base (use recreate=True na primeira vez)
    # Após a primeira carga, use recreate=False para não reprocessar
    load_knowledge_base(knowledge, recreate=False)
    
    print("\n" + "="*60)
    print("Agente pronto! Faça suas perguntas (digite 'sair' para encerrar)")
    print("="*60 + "\n")
    
    # Loop de conversação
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
