# Agente Agno com AWS Bedrock e Claude Sonnet 3.5

Agente simples usando Agno que responde perguntas baseadas em arquivos locais, utilizando AWS Bedrock com Claude Sonnet 3.5.

## 📋 Características

- ✅ Usa Claude Sonnet 3.5 via AWS Bedrock
- ✅ Suporta múltiplos formatos de arquivo (PDF, TXT, MD, DOCX)
- ✅ Busca híbrida (vetorial + keywords) usando LanceDB
- ✅ Embeddings com OpenAI text-embedding-3-small
- ✅ Fácil migração futura para S3

## 🚀 Instalação

### 1. Configurar variáveis de ambiente
```bash
cp .env.example .env
# Edite o .env com suas credenciais AWS, OpenAI e as do banco:
# DB_USER, DB_PASSWORD, DB_NAME, DATABASE_URL
```

### 2. Subir a infraestrutura

```bash
docker-compose up -d --build
#Este comando builda a imagem Python 3.11-slim otimizada e sobe o banco PostgreSQL com healthcheck.
```

### 3. Acompanhar execução
```bash
docker-compose logs -f server
```

## ⚙️ Configuração

### 1. ⚙️ Configuração do arquivo .env
#### Seu arquivo .env deve conter as seguintes chaves:

```bash
# AWS Bedrock
AWS_ACCESS_KEY_ID=sua_key
AWS_SECRET_ACCESS_KEY=seu_secret
AWS_REGION=us-east-1

# OpenAI (Para Embeddings)
OPENAI_API_KEY=sk-...

# PostgreSQL (Infra Docker)
DB_USER=docker
DB_PASSWORD=docker
DB_NAME=residai_db
DATABASE_URL=postgresql://docker:docker@postgres_db:5432/residai_db
```

### 2. Habilitar Claude no AWS Bedrock

1. Acesse o console AWS Bedrock
2. Vá em "Model access"
3. Solicite acesso ao modelo: `s.anthropic.claude-3-5-sonnet-20241022-v2:0`

## 📂 Estrutura do Projeto

```
.
├── agent.py              # Código principal do agente
├── requirements.txt      # Dependências Python
├── Dockerfile            # Imagem Python otimizada (Multi-stage)
├── docker-compose.yml    # Orquestração (API + Postgres)
├── .env.example          # Exemplo de configuração
├── .env                  # Variáveis de ambiente (não versionado)
├── documents/            # Pasta com seus documentos (criar)
│   ├── documento1.pdf
│   ├── documento2.txt
│   └── documento3.md
└── data/
    └── lancedb/          # Banco vetorial (criado automaticamente)
```

## 🎯 Uso

### 1. Adicionar documentos

Coloque seus arquivos na pasta `documents/`:

```bash
mkdir documents
cp seus_arquivos.pdf documents/
```

Formatos suportados:
- PDF (`.pdf`)
- Texto (`.txt`)
- Markdown (`.md`)
- Word (`.docx`)

### 2. Primeira execução

Na primeira execução, ou quando adicionar novos arquivos, você deve garantir que o Agno processe a base de conhecimento:

```python
# Edite agent.py e mude para recreate=True
load_knowledge_base(agent, recreate=True)
```
### 3. Interagir com o Agente
Se estiver usando Docker, você pode entrar no container para rodar o modo interativo:

```bash
docker exec -it residai-agno-server python agent.py
```

### 4. Execuções seguintes

Após processar os documentos uma vez, use `recreate=False`:

```python
load_knowledge_base(agent, recreate=False)
```

### 4. Fazer perguntas

```
Agente pronto! Faça suas perguntas (digite 'sair' para encerrar)

🤔 Você: Qual é o assunto principal dos documentos?

🤖 Assistente:
[Resposta baseada nos documentos...]
```

## 🔄 Migração Futura para S3

Quando quiser migrar os documentos para S3, você pode:

### Opção 1: S3KnowledgeBase

```python
from agno.knowledge.s3 import S3KnowledgeBase

knowledge_base = S3KnowledgeBase(
    bucket_name="seu-bucket",
    prefix="documentos/",
    vector_db=LanceDb(...),
)
```

### Opção 2: PDFUrlKnowledgeBase (para PDFs via URL)

```python
from agno.knowledge.pdf_url import PDFUrlKnowledgeBase

knowledge_base = PDFUrlKnowledgeBase(
    urls=[
        "https://seu-bucket.s3.amazonaws.com/doc1.pdf",
        "https://seu-bucket.s3.amazonaws.com/doc2.pdf",
    ],
    vector_db=LanceDb(...),
)
```

## 🛠️ Personalização

### Mudar o modelo

```python
model = AwsBedrock(
    id="anthropic.claude-3-opus-20240229-v1:0",  # Claude Opus
    # ou
    id="anthropic.claude-3-haiku-20240307-v1:0",  # Claude Haiku
)
```

### Usar embedder diferente

Em vez de OpenAI, você pode usar outros embedders:

```python
from agno.embedder.bedrock import BedrockEmbedder

embedder = BedrockEmbedder(
    model="amazon.titan-embed-text-v1"
)
```

### Usar vector database diferente

```python
# PostgreSQL com pgvector
from agno.vectordb.pgvector import PgVector

vector_db = PgVector(
    table_name="documents",
    db_url="postgresql+psycopg://user:pass@localhost:5432/db"
)
```

## 📊 Debug

Para ver detalhes do processamento:

```python
agent = Agent(
    ...,
    debug_mode=True,  # Ativa logs detalhados
    show_tool_calls=True,  # Mostra buscas no knowledge base
)
```

## ⚠️ Troubleshooting

### Erro: ModuleNotFoundError

```bash
pip install --upgrade agno boto3 lancedb
```

### Erro: AWS Credentials

Verifique:
```bash
aws configure list
aws bedrock list-foundation-models --region us-east-1
```

### Erro: OpenAI API Key

```bash
echo $OPENAI_API_KEY
```

### Documentos não encontrados

Certifique-se de:
1. Usar `recreate=True` na primeira vez
2. Arquivos estão na pasta `documents/`
3. Formatos são suportados

## 📚 Recursos

- [Documentação Agno](https://docs.agno.com)
- [AWS Bedrock Docs](https://docs.aws.amazon.com/bedrock/)
- [LanceDB Docs](https://lancedb.github.io/lancedb/)

## 🤝 Contribuindo

Sinta-se livre para abrir issues e pull requests!

## 📄 Licença

MIT
