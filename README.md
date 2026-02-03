# Support Agent AI

## Assistente Inteligente de Atendimento e Conhecimento Corporativo

O **Support Agent AI** é um assistente conversacional corporativo projetado para integrar **recuperação de conhecimento técnico baseada em documentos** com **consulta inteligente de tickets de atendimento**, unificando dados estruturados e não estruturados em uma única experiência conversacional.

O projeto demonstra a construção de um sistema moderno de IA aplicada ao suporte técnico e atendimento corporativo, utilizando arquitetura modular, recuperação vetorial e roteamento inteligente de intenções.

A solução foi construída com foco em:

- Engenharia modular e escalável
- Integração entre documentação e dados operacionais
- Respostas fundamentadas em fontes reais
- Experiência conversacional natural
- Arquitetura pronta para evolução empresarial

---

## Demonstração da Interface

Abaixo estão exemplos reais de uso do sistema em funcionamento.

### 1. Consulta de Atendimento e Continuidade de Conversa

> O usuário consulta um ticket e continua a conversa sem repetir o número do atendimento.


![Consulta de atendimento](docs/images/demo-print-1.png)


---

### 2. Perguntas Baseadas em Documentação Técnica

> Respostas geradas a partir de manuais e documentos internos usando RAG.


![Perguntas técnicas](docs/images/demo-print-2.png)


---

### 3. Consulta de Garantia e Assistência Técnica

> O sistema combina múltiplos documentos para responder perguntas operacionais.


![Garantia e assistência](docs/images/demo-print-3.png)


---

### 4. Organização do Projeto e Arquitetura de Código

> Estrutura modular do backend e frontend.


![Estrutura do projeto no VS Code](docs/images/demo-print-4.png)


---

## Principais Funcionalidades

### Chat Conversacional Inteligente

Interface conversacional capaz de manter contexto por usuário, permitindo diálogos naturais e contínuos.

---

### Recuperação de Conhecimento via RAG

O sistema utiliza Retrieval-Augmented Generation para responder perguntas com base em documentos internos.

Fluxo simplificado:

1. Carregamento de documentos locais
2. Segmentação em blocos semânticos
3. Geração de embeddings vetoriais
4. Indexação com FAISS
5. Recuperação por similaridade
6. Geração de resposta via LLM

Isso reduz alucinações e garante respostas fundamentadas em fontes reais.

---

### Consulta Inteligente de Tickets

Consulta de registros de atendimento armazenados em banco relacional, suportando perguntas como:

- Status do atendimento
- Defeito registrado
- Descrição do chamado
- Data do atendimento

O sistema mantém contexto, permitindo continuidade de perguntas sem repetir o ticket.

---

### Roteamento Inteligente de Perguntas

Um serviço de roteamento decide automaticamente se a pergunta deve ser respondida por:

- Consulta de tickets
- Pipeline documental (RAG)

O roteamento utiliza estratégia híbrida:

- Heurísticas rápidas para evitar custo desnecessário
- Uso de LLM apenas em casos ambíguos
- Saída estruturada para evitar erros de interpretação

---

## Arquitetura do Sistema

Fluxo geral:

```
Usuário
   ↓
Frontend Web
   ↓
API Flask
   ↓
Router de Intenções
   ↓
 ┌───────────────┬──────────────────┐
 │               │                  │
 │   Serviço de Tickets        Pipeline RAG
 │               │                  │
 │      SQLite            FAISS + Documentos
 │               │                  │
 └───────────────┴──────────────────┘
   ↓
Resposta ao usuário
```

A arquitetura separa claramente API, serviços, recuperação vetorial e persistência.

---

## Stack Tecnológica

### Backend

- Python
- Flask
- LangChain
- LangChain Community
- OpenAI API
- FAISS
- SQLite

### Pipeline RAG

- OpenAI Embeddings
- FAISS Vector Store
- Recursive Character Text Splitter
- Conversational Retrieval Chain

### Inteligência Conversacional

- ChatOpenAI
- Memory buffer por sessão
- System prompts especializados

### Frontend

- Streamlit
- Comunicação REST com backend

---

## Decisões de Engenharia

### Separação de Serviços

Cada responsabilidade foi isolada:

- Roteamento de perguntas
- Consulta de tickets
- Recuperação documental
- API

Isso reduz acoplamento e facilita evolução.

---

### Estratégia de Roteamento Híbrido

Heurísticas evitam chamadas desnecessárias ao LLM, reduzindo custo e latência.

LLM é utilizado apenas quando necessário.

---

### Recuperação Vetorial Local

FAISS é executado localmente, garantindo:

- Baixa latência
- Independência de serviços externos
- Facilidade de implantação

---

### Contexto Conversacional

O sistema mantém memória por cliente, permitindo continuidade natural de diálogo.

---

## Organização do Projeto

```
backend/
 ├── src/
 │   ├── api/
 │   ├── core/
 │   ├── data/
 │   ├── services/
 │   ├── prompts/
 │   └── utils/
 ├── documents/
 ├── faiss_index/
 └── atendimentos.db

frontend/
 ├── .chat_history/
 ├── assets/
 └── app.py
```

---

## Execução do Projeto

### 1. Clonar repositório

```bash
git clone <repo>
cd backend
```

### 2. Criar ambiente virtual

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar variáveis de ambiente

Criar `.env`:

```
OPENAI_API_KEY=your_key_here
```

### 5. Criar base de dados

```bash
python -m src.data.seed
```

### 6. Iniciar backend

```bash
python -m src.api.app
```

Backend disponível em:

```
http://127.0.0.1:5000
```

Iniciar o frontend (Streamlit):

```bash
cd frontend
streamlit run app.py
```

---

## Próximos Passos

Evoluções planejadas incluem:

- Persistência de memória conversacional
- Suporte multiusuário escalável
- Autenticação de usuários
- Painel administrativo
- Monitoramento e métricas de uso
- Containerização e deploy em nuvem

---

## Objetivo do Projeto

O Support Agent AI demonstra como integrar IA generativa, recuperação vetorial e dados operacionais em um sistema conversacional aplicável a cenários corporativos reais.

