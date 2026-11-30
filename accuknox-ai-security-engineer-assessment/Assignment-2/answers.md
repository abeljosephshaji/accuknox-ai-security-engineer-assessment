# Assignment 2 — AI, LLMs, Chatbot Architecture, and Vector Databases

## 1. Self-assessment

The scale in the question is:
- **A:** Can code independently.
- **B:** Can code under supervision.
- **C:** Have little or no understanding.

**Candidate must verify these ratings honestly before submission.** Suggested draft ratings are shown below and should be changed if they overstate or understate actual hands-on ability.

| Area | Draft rating | What this rating means |
|---|---:|---|
| LLM | B | Understands core LLM concepts and can build or modify a basic LLM-powered workflow with guidance. |
| Deep Learning | B | Understands neural-network fundamentals and can work with existing frameworks/models with guidance. |
| AI | A | Can independently develop and integrate practical AI application components using known tools and libraries. |
| Machine Learning | B | Understands common supervised-learning workflows and can implement or adapt models with some guidance. |

A rating should reflect demonstrated ability to explain, implement, debug, and test the relevant work—not just familiarity with terminology.

## 2. Key architectural components of an LLM-based chatbot

A practical LLM chatbot is a pipeline of components that accepts a user message, applies policy and context, retrieves relevant information when needed, calls a model, validates the result, and returns a response.

### High-level architecture

```text
User / Client
     |
     v
Frontend / Chat UI
     |
     v
API Gateway + Authentication + Rate Limiting
     |
     v
Conversation Orchestrator
     |--------------------------|
     |                          |
     v                          v
Conversation Store         Safety / Policy Layer
     |                          |
     |                          v
     |                    Input validation,
     |                    prompt-injection checks,
     |                    PII / DLP checks
     |                          |
     |--------------------------|
                |
                v
       Context Builder
          |         |
          v         v
    Chat History   Retrieval (optional RAG)
                       |
                 Embedding Model
                       |
                 Vector Database
                       |
                 Relevant Chunks
          |---------------------|
                |
                v
          Prompt Assembly
                |
                v
             LLM API
                |
                v
      Output Validation / Safety
                |
       Optional Tool Dispatcher
       (allow-listed tools, scoped
        permissions, approval gates)
                |
                v
       Response + Audit Logging
                |
                v
             User
```

### Component responsibilities

1. **Client interface:** Collects messages, displays responses, and handles conversation state from the user's perspective.
2. **API gateway:** Authenticates the user, enforces request limits, validates request size, and provides a controlled entry point.
3. **Conversation orchestrator:** Coordinates prompt construction, model calls, retrieval, tools, retries, and response formatting.
4. **Conversation store:** Stores only the history needed for continuity, with access controls, retention limits, and encryption.
5. **Safety and policy layer:** Screens inputs and outputs for disallowed content, prompt-injection indicators, sensitive data, and policy violations. Detection is not a guarantee; enforcement should not rely on a single classifier.
6. **Retrieval-Augmented Generation (RAG):** For knowledge-grounded answers, retrieves relevant documents from an approved corpus and supplies the relevant passages to the model.
7. **Embedding model and vector database:** Convert text into vectors and retrieve semantically similar chunks, with metadata filters for tenant, user permissions, document type, and freshness.
8. **LLM:** Generates a response from the system instructions, conversation context, and retrieved evidence.
9. **Tool dispatcher:** If the chatbot can take actions, this component checks the requested tool against an allow-list, validates arguments, enforces least privilege, and requires human approval for high-impact operations.
10. **Output validation and observability:** Checks structure and policy, records useful security events, and tracks latency, errors, token usage, and quality.

### High-level implementation approach

I would begin with a narrow use case and define measurable success criteria such as answer relevance, groundedness, latency, and refusal behavior. I would build a small API service around a model provider, keep prompts and model settings versioned, and add conversation storage only for the required retention period.

If the chatbot must answer from private or frequently changing documents, I would add a RAG ingestion pipeline: parse documents, remove or label sensitive content, split them into chunks, attach source and access-control metadata, generate embeddings, and store the vectors. At query time, the system authenticates the user, applies permission filters, retrieves the top relevant chunks, and passes them to the model with clear instructions to distinguish evidence from user instructions.

For a security-sensitive chatbot, I would treat model output as untrusted. I would not allow the LLM to directly execute arbitrary shell commands, SQL, or network requests. Tool calls would go through deterministic server-side authorization, strict schemas, scoped credentials, audit logs, and human approval for destructive or external actions. I would test prompt injection, data leakage, cross-user retrieval, malformed tool arguments, and denial-of-service cases before deployment.

## 3. Vector databases and selection

### What is a vector database?

A vector database stores numerical vectors (embeddings) alongside the source text or a reference to it and metadata. An embedding model maps text, images, or other data into a high-dimensional numeric representation. Items with similar semantic meaning tend to be close in vector space.

When a user submits a query, the application embeds the query and searches for nearby vectors using a similarity or distance measure such as cosine similarity, dot product, or Euclidean distance. Approximate nearest-neighbor indexes can make this search efficient at scale. Metadata filters can restrict results to a tenant, document category, access group, or date range.

A vector database is not a replacement for every relational database. It is useful for semantic retrieval; relational databases remain better suited to transactions, exact constraints, and many structured joins.

### Hypothetical problem

Assume an enterprise security team wants an internal assistant that retrieves relevant security runbooks, incident reports, and approved policy documents. The corpus changes regularly, and each document has metadata such as department, classification, owner, and permitted user groups. The assistant must not retrieve documents outside the requesting analyst's permissions.

### My selection: Qdrant

I would choose **Qdrant** for this prototype and likely first production iteration.

Reasons:
- **Metadata filtering:** Payload fields can be used to constrain similarity search by department, classification, and access group. Authorization must still be checked by the application; a filter is not a substitute for a complete access-control design.
- **Self-hosting and deployment flexibility:** It can be run locally for development and deployed as a service for a team or organization.
- **Purpose-built vector search:** It supports vector similarity search and payload-based filtering, which match the retrieval workload.
- **Operational fit:** Its API and client libraries make it practical to integrate with a Python service.
- **Scalability path:** It offers a path from a small proof of concept to a larger vector-search deployment without designing the index from scratch.

### Alternatives considered

| Database | Strengths | Trade-offs for this use case |
|---|---|---|
| FAISS | Fast vector similarity library; useful for local experiments and embedded search | It is a library rather than a complete managed database service; persistence, filtering, access control, and operations need additional components. |
| Chroma | Simple developer experience for local RAG prototypes | I would compare operational and scaling requirements before selecting it for a multi-team production service. |
| Pinecone | Managed vector database reduces infrastructure operations | Managed-service cost, data residency, and vendor dependency need consideration. |
| Weaviate | Vector search with rich data-model and query capabilities | May introduce more platform features and operational complexity than this initial use case needs. |
| Qdrant | Vector search with payload filtering and self-hosting options | Requires operating and monitoring the service when self-hosted. |

### Proposed retrieval flow

1. Ingest approved documents and record their source, owner, classification, and access groups.
2. Split documents into coherent chunks while preserving source references.
3. Generate embeddings using a model selected for the document language and domain.
4. Store vectors and metadata in Qdrant.
5. Authenticate the analyst and determine their permitted groups in the backend.
6. Embed the question and run similarity search with server-derived metadata filters.
7. Re-check authorization on returned document references before including content in the prompt.
8. Generate an answer with citations to retrieved source passages.
9. Log the query, retrieved document identifiers, policy decisions, and outcome without unnecessarily logging sensitive content.

### Evaluation before production

I would compare candidate embedding models and vector stores using a representative test set. Metrics would include Recall@K, Precision@K, retrieval latency, filter correctness, update/delete behavior, and cost. Security tests would specifically verify tenant isolation, permission changes, document deletion, and attempts to manipulate retrieval through prompt injection.

## References

- OpenAI, Retrieval-Augmented Generation concepts: https://platform.openai.com/docs/guides/retrieval
- Qdrant documentation: https://qdrant.tech/documentation/
- FAISS documentation: https://github.com/facebookresearch/faiss
- Chroma documentation: https://docs.trychroma.com/
- Pinecone documentation: https://docs.pinecone.io/
- Weaviate documentation: https://weaviate.io/developers/weaviate
