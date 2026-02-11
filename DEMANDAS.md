# 📋 Demandas do Projeto - API Agente Agno

## 🎯 Objetivo do Projeto
Transformar o agente CLI atual em uma API REST usando FastAPI, com autenticação JWT, banco de dados PostgreSQL, sistema de sessões, streaming de respostas e controle de uso de tokens.

---

## 🐳 FASE 0: Infraestrutura Base

### [INFRA-001] Configurar Docker Compose (SP: 2)
**Descrição:** Criar docker-compose.yml com PostgreSQL e aplicação Python interligados.

**Critérios de Aceite:**
- [x] Container PostgreSQL 15+ configurado
- [x] Container Python 3.11+ configurado
- [x] Volumes persistentes para banco e LanceDB
- [x] Network interna entre containers
- [x] Variáveis de ambiente via .env
- [x] Healthcheck para PostgreSQL
- [x] README atualizado com comandos docker

**Arquivos:**
- `docker-compose.yml`
- `Dockerfile`
- `.dockerignore`
- `.env.example` (atualizado)

---

## 📊 FASE 1: Banco de Dados e Modelos

### [DB-001] Criar Schema do Banco de Dados (SP: 2)
**Descrição:** Definir modelos SQLAlchemy para usuários, sessões, mensagens e uso de tokens.

**Critérios de Aceite:**
- [ ] Modelo `User` com: uuid (PK), nome, email (unique), senha_hash, last_login, used_tokens, created_at
- [ ] Modelo `Session` com: uuid (PK), user_id (FK), created_at, updated_at, is_active
- [ ] Modelo `Message` com: uuid (PK), session_id (FK), role (user/assistant), content, tokens_used, created_at
- [ ] Modelo `TokenUsage` com: uuid (PK), user_id (FK), tokens_used, cost_estimate, created_at
- [ ] Índices apropriados (email, user_id, session_id)

**Arquivos:**
- `app/models/user.py`
- `app/models/session.py`
- `app/models/message.py`
- `app/models/token_usage.py`
- `app/database.py`

---

### [DB-002] Configurar Alembic para Migrations (SP: 1)
**Descrição:** Configurar Alembic e criar migration inicial.

**Critérios de Aceite:**
- [ ] Alembic configurado com async support
- [ ] Migration inicial criada
- [ ] Script para rodar migrations no Docker
- [ ] Comando `docker-compose up` roda migrations automaticamente

**Arquivos:**
- `alembic.ini`
- `alembic/env.py`
- `alembic/versions/001_initial.py`

---

## 🔐 FASE 2: Autenticação

### [AUTH-001] Implementar Sistema de Autenticação JWT (SP: 3)
**Descrição:** Criar sistema completo de autenticação com JWT (7 dias de validade).

**Critérios de Aceite:**
- [ ] Função para hash de senha com bcrypt
- [ ] Função para gerar JWT com expiração de 7 dias
- [ ] Função para validar JWT
- [ ] Middleware de autenticação que retorna 401 se token inválido/expirado
- [ ] Dependency `get_current_user` para proteger rotas
- [ ] Secret key configurável via env

**Arquivos:**
- `app/auth/jwt.py`
- `app/auth/password.py`
- `app/auth/dependencies.py`

---

### [AUTH-002] Criar Rotas de Signup e Login (SP: 2)
**Descrição:** Implementar endpoints de cadastro e autenticação.

**Critérios de Aceite:**
- [ ] `POST /api/auth/signup` - cria usuário e retorna token
- [ ] `POST /api/auth/login` - valida credenciais e retorna token
- [ ] Validação de email único
- [ ] Validação de senha (mínimo 8 caracteres)
- [ ] Atualiza `last_login` no login
- [ ] Retorna 400 para dados inválidos
- [ ] Retorna 409 para email duplicado

**Arquivos:**
- `app/routers/auth.py`
- `app/schemas/auth.py`

---

## 🤖 FASE 3: Integração com Agente

### [AGENT-001] Refatorar Agente para Uso em API (SP: 2)
**Descrição:** Adaptar código do agente para ser usado como serviço na API.

**Critérios de Aceite:**
- [ ] Classe `AgentService` que encapsula lógica do agente
- [ ] Método para inicializar agente (singleton ou pool)
- [ ] Método para processar mensagem e retornar resposta
- [ ] Método para obter tokens usados da resposta do Claude
- [ ] Tratamento de erros AWS/OpenAI
- [ ] Configuração via variáveis de ambiente

**Arquivos:**
- `app/services/agent_service.py`
- `app/core/config.py`

---

### [AGENT-002] Implementar Sistema de Sessões (SP: 3)
**Descrição:** Criar gerenciamento de sessões de conversação com contexto.

**Critérios de Aceite:**
- [ ] Criar nova sessão automaticamente se não existir
- [ ] Carregar histórico de mensagens da sessão
- [ ] Limitar contexto a últimas N mensagens (ex: 20)
- [ ] Se contexto > X tokens, chamar GPT para resumir
- [ ] Salvar mensagens (user + assistant) no banco
- [ ] Registrar tokens usados por mensagem
- [ ] Endpoint `POST /api/sessions` para criar sessão manualmente
- [ ] Endpoint `GET /api/sessions` para listar sessões do usuário

**Arquivos:**
- `app/services/session_service.py`
- `app/services/context_service.py`
- `app/routers/sessions.py`

---

### [AGENT-003] Criar Endpoint de Chat com Streaming (SP: 3)
**Descrição:** Implementar rota de chat com resposta em streaming (SSE).

**Critérios de Aceite:**
- [ ] `POST /api/agent/chat` com Bearer token obrigatório
- [ ] Recebe: `session_id` (opcional), `message`
- [ ] Retorna resposta em streaming (Server-Sent Events)
- [ ] Salva mensagem do usuário no banco
- [ ] Salva resposta do assistente no banco
- [ ] Registra tokens usados em `TokenUsage`
- [ ] Atualiza `used_tokens` do usuário
- [ ] Retorna 401 se token inválido
- [ ] Retorna 404 se sessão não pertence ao usuário

**Arquivos:**
- `app/routers/agent.py`
- `app/schemas/agent.py`

---

## 📁 FASE 4: Gerenciamento de Documentos

### [DOCS-001] Criar Endpoint de Upload de Documentos (SP: 3)
**Descrição:** Implementar upload de arquivos para knowledge base compartilhada.

**Critérios de Aceite:**
- [ ] `POST /api/documents/upload` com Bearer token
- [ ] Aceita múltiplos arquivos (PDF, TXT, MD, DOCX)
- [ ] Valida tipo e tamanho de arquivo (max 10MB por arquivo)
- [ ] Salva arquivos em `./documents`
- [ ] Processa e adiciona ao LanceDB automaticamente
- [ ] Retorna lista de arquivos processados com sucesso/erro
- [ ] Endpoint `GET /api/documents` lista documentos disponíveis
- [ ] Endpoint `DELETE /api/documents/{filename}` remove documento

**Arquivos:**
- `app/routers/documents.py`
- `app/services/document_service.py`
- `app/schemas/document.py`

---

## 🛡️ FASE 5: Segurança e Limites

### [SEC-001] Implementar Rate Limiting (SP: 2)
**Descrição:** Adicionar limite de 10 requests por minuto por usuário.

**Critérios de Aceite:**
- [ ] Middleware de rate limiting usando slowapi ou similar
- [ ] Limite de 10 requests/minuto por IP ou user_id
- [ ] Retorna 429 (Too Many Requests) quando exceder
- [ ] Header `X-RateLimit-Remaining` na resposta
- [ ] Aplicado em todas as rotas exceto health check

**Arquivos:**
- `app/middleware/rate_limit.py`

---

### [SEC-002] Adicionar Validações e Sanitização (SP: 1)
**Descrição:** Garantir validação de inputs e segurança básica.

**Critérios de Aceite:**
- [ ] Validação de email com regex
- [ ] Sanitização de inputs (trim, escape)
- [ ] Validação de tamanho de mensagens (max 5000 chars)
- [ ] CORS configurado adequadamente
- [ ] Headers de segurança (helmet)

**Arquivos:**
- `app/middleware/security.py`
- `app/core/validators.py`

---

## 📊 FASE 6: Monitoramento e Logs

### [MON-001] Implementar Sistema de Logs (SP: 1)
**Descrição:** Configurar logging estruturado para debug e monitoramento.

**Critérios de Aceite:**
- [ ] Logs estruturados (JSON) com timestamp
- [ ] Níveis: DEBUG, INFO, WARNING, ERROR
- [ ] Log de requests (método, path, status, tempo)
- [ ] Log de erros com stack trace
- [ ] Log de uso de tokens
- [ ] Rotação de logs

**Arquivos:**
- `app/core/logging.py`

---

### [MON-002] Criar Endpoints de Health e Métricas (SP: 1)
**Descrição:** Adicionar endpoints para monitoramento da aplicação.

**Critérios de Aceite:**
- [ ] `GET /health` - retorna status da API e banco
- [ ] `GET /api/users/me` - retorna dados do usuário autenticado
- [ ] `GET /api/users/me/usage` - retorna estatísticas de uso de tokens
- [ ] Não requer autenticação em `/health`

**Arquivos:**
- `app/routers/health.py`
- `app/routers/users.py`

---

## 📚 FASE 7: Documentação e Testes

### [DOC-001] Documentar API com OpenAPI (SP: 1)
**Descrição:** Garantir documentação completa da API via Swagger.

**Critérios de Aceite:**
- [ ] Todos os endpoints documentados
- [ ] Schemas de request/response definidos
- [ ] Exemplos de uso em cada endpoint
- [ ] Documentação de autenticação (Bearer token)
- [ ] Tags organizando endpoints por categoria
- [ ] Acessível em `/docs` e `/redoc`

**Arquivos:**
- `app/main.py` (configuração OpenAPI)
- Docstrings em todos os routers

---

### [TEST-001] Criar Testes Básicos (SP: 2)
**Descrição:** Implementar testes essenciais para rotas principais.

**Critérios de Aceite:**
- [ ] Testes de signup/login
- [ ] Testes de autenticação (token válido/inválido)
- [ ] Testes de criação de sessão
- [ ] Testes de rate limiting
- [ ] Testes de upload de documento
- [ ] Coverage mínimo de 60%
- [ ] Comando `pytest` funcional no Docker

**Arquivos:**
- `tests/test_auth.py`
- `tests/test_agent.py`
- `tests/test_documents.py`
- `tests/conftest.py`

---

## 📦 Estrutura Final do Projeto

```
residai_agno/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .dockerignore
├── alembic.ini
├── alembic/
│   └── versions/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── core/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── validators.py
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   ├── message.py
│   │   └── token_usage.py
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── agent.py
│   │   └── document.py
│   ├── auth/
│   │   ├── jwt.py
│   │   ├── password.py
│   │   └── dependencies.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── agent.py
│   │   ├── sessions.py
│   │   ├── documents.py
│   │   ├── users.py
│   │   └── health.py
│   ├── services/
│   │   ├── agent_service.py
│   │   ├── session_service.py
│   │   ├── context_service.py
│   │   └── document_service.py
│   └── middleware/
│       ├── rate_limit.py
│       └── security.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_agent.py
│   └── test_documents.py
├── documents/
└── data/
    └── lancedb/
```

---

## 🎯 Resumo de Story Points

| Fase | Demandas | Total SP |
|------|----------|----------|
| FASE 0: Infraestrutura | 1 | 2 |
| FASE 1: Banco de Dados | 2 | 3 |
| FASE 2: Autenticação | 2 | 5 |
| FASE 3: Agente | 3 | 8 |
| FASE 4: Documentos | 1 | 3 |
| FASE 5: Segurança | 2 | 3 |
| FASE 6: Monitoramento | 2 | 2 |
| FASE 7: Documentação | 2 | 3 |
| **TOTAL** | **15** | **29** |

---

## 🚀 Ordem Sugerida de Implementação

1. **Sprint 1** (9 SP): INFRA-001 → DB-001 → DB-002 → AUTH-001
2. **Sprint 2** (8 SP): AUTH-002 → AGENT-001 → SEC-002 → MON-001
3. **Sprint 3** (9 SP): AGENT-002 → AGENT-003 → MON-002
4. **Sprint 4** (6 SP): DOCS-001 → SEC-001 → DOC-001
5. **Sprint 5** (2 SP): TEST-001

---

## 📝 Notas Importantes

### Sobre Tokens do Claude
- O AWS Bedrock retorna informações de uso na resposta
- Acessar via `response['usage']['input_tokens']` e `response['usage']['output_tokens']`
- Calcular custo aproximado: Claude Sonnet 3.5 = $3/M input tokens, $15/M output tokens

### Sobre Contexto e Resumo
- Quando contexto > 8000 tokens, chamar GPT-3.5-turbo para resumir
- Prompt de resumo: "Resuma os principais pontos desta conversa em até 500 tokens"
- Usar resumo + últimas 5 mensagens como contexto

### Sobre Streaming
- FastAPI suporta `StreamingResponse` com generator
- Usar `yield` para enviar chunks da resposta
- Formato SSE: `data: {json}\n\n`

### Variáveis de Ambiente Necessárias
```env
# AWS
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1

# OpenAI
OPENAI_API_KEY=

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/agno_db

# JWT
JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
JWT_EXPIRE_DAYS=7

# App
ENVIRONMENT=production
DEBUG=false
```

---

## ✅ Definition of Done

Uma demanda está completa quando:
- [ ] Código implementado e funcionando
- [ ] Testes passando (quando aplicável)
- [ ] Documentação atualizada
- [ ] Code review aprovado
- [ ] Merge na branch main
- [ ] Deploy em ambiente de staging testado
