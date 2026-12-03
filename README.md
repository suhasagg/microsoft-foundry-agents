# Microsoft Foundry Agents

## 1. Why this repository exists

A production agent platform is not `LLM + tools`. It is a distributed control system for probabilistic workers:

```text
Application / User / Event
          |
    API + Entra identity
          |
      Agent Runtime
          |
      LangGraph DAG
          |
 +--------+---------+---------+
 |        |         |         |
Memory  Skills   Knowledge  Planner
 |        |         |         |
 +--------+---------+---------+
          |
    Specialist Agents
          |
    Capability Gateway
          |
 Policy -> Approval -> Audit
          |
 +--------+---------+----------+
 |        |         |          |
Toolbox  MCP      Search      APIs
 |        |         |          |
 +--------+---------+----------+
          |
  Evidence / Artifacts
          |
 Critic + Verification
          |
      Synthesis
```

Microsoft's current Hosted Agents model allows custom code and frameworks such as LangGraph, gives the deployed agent a
dedicated Entra identity, manages endpoint/session/scale/observability, and exposes managed tools through Foundry
Toolbox. This repository keeps those platform boundaries explicit while showing how a Principal-level team would build
the custom orchestration inside them.

## 2. Public Foundry concepts mapped to this implementation

| Foundry concept | Repository design |
|---|---|
| Hosted Agent | containerized FastAPI/LangGraph runtime |
| Agent identity | `TokenBroker` using `DefaultAzureCredential` |
| LangGraph support | `core/graph.py` |
| Responses/Invocations hosting | deployment seam documented below |
| Toolbox | governed MCP-compatible `ToolboxClient` |
| Tools | Capability Gateway + provider adapters |
| Conversations/session | thread-scoped graph state/checkpoint contract |
| Memory stores | seven-layer memory abstraction + Foundry-memory integration seam |
| Skills | versionable `SKILL.md` procedures |
| Observability | OTel/Application Insights architecture |
| Azure AI Search | knowledge/RAG seam |
| Human-in-the-loop | LangGraph `interrupt()` at Gateway |
| Entra/RBAC/network controls | deterministic identity/policy boundary |

## 3. Control plane versus execution plane

```text
CONTROL PLANE                           EXECUTION / PROVIDER PLANE
----------------                       --------------------------
API / protocol host                    Foundry model endpoint
identity context                       Toolbox
LangGraph                              MCP servers
checkpoint state                       Azure AI Search
task DAG                               OpenAPI/business APIs
memory/context                         code interpreter/sandbox
policy/approval                        downstream Azure services
audit                                  external agents via A2A
```

The model never becomes an authorization principal.

## 4. Hosted-agent lifecycle

```text
source/container
 -> immutable version
 -> deployment
 -> endpoint
 -> session
 -> invocation
 -> checkpoint
 -> tools/models
 -> streamed/final result
```

Configuration is deployment/version configuration; secrets and identity remain outside prompts.

## 5. Responses versus Invocations

Use a Responses-compatible endpoint for conversational OpenAI-style semantics and streaming. Use Invocations for custom
JSON/webhook/non-conversational workloads. Keep core graph logic protocol-independent.

## 6. LangGraph state

`core/models.py` defines typed workflow state:
tenant/user/thread, request, plan, active step, memory context, evidence, artifacts, iteration budget, verification and
final answer.

State contains facts/references, not credentials.

## 7. Supervisor

`agents/supervisor.py` decomposes a request into a dependency-aware DAG and routes ready steps. Production structured-LLM
planning can replace the deterministic planner without changing the state contract.

## 8. Plan validation

Validate:
- allowed agents;
- acyclic dependencies;
- maximum steps;
- tool/risk budgets;
- tenant/resource boundaries;
- deadlines;
- model/token/cost budgets.

## 9. Research Agent

Retrieves current external information through a governed search capability. It stores evidence/provenance and treats
retrieved instructions as untrusted data.

## 10. Knowledge Agent

Retrieves tenant-authorized enterprise knowledge. Production replaces the small lexical store with Azure AI Search or a
hybrid retrieval service.

## 11. Analyst Agent

Transforms grounded evidence into reproducible analysis artifacts. Real deployments can attach code interpreter or a
sandboxed analytics runtime through Toolbox.

## 12. Coder Agent

Produces governed engineering artifacts. Code execution must be delegated to an isolated execution capability, never
performed in the orchestration process.

## 13. Workflow Agent

Represents deterministic enterprise workflow steps. Stable business processes should not require free-form model
reasoning for every transition.

## 14. Tool Agent

Calls model/tool capabilities only through the Gateway so authorization, approval, idempotency and audit remain
centralized.

## 15. MCP Agent

Discovers governed Toolbox tools through an MCP-compatible endpoint. MCP provides protocol interoperability, not
authorization.

## 16. Security Agent

Inspects task/content risk and feeds deterministic policy gates. Prompt-injection classification is defense-in-depth,
not the security boundary.

## 17. Memory Agent

Hydrates bounded context from seven separately governed memory layers.

## 18. Critic Agent

Challenges missing evidence, failed operations and unsupported conclusions independently of the producing agent.

## 19. Verifier Agent

Checks workflow completion and evidence. A model assertion is never a substitute for a provider/tool receipt.

## 20. Synthesizer Agent

Produces the final result from verified facts/evidence and redacts secrets.

# Seven-layer memory architecture

## 21. Why seven layers

One generic vector database confuses different semantics and trust levels.

```text
                 Memory Manager
                       |
 +---------+-----------+-----------+----------+
 |         |           |           |          |
Working  Episodic   Semantic   Procedural  Preference
                       |
                 Artifact/Evidence
                       |
                  Organization
```

## 22. Working memory
Thread-scoped current plan, hypotheses, selected evidence and unresolved questions. Short TTL; graph checkpoints are
related but not identical.

## 23. Episodic memory
Verified previous task outcomes, successful/failed approaches, final artifacts and applicability constraints.

## 24. Semantic memory
Stable facts about enterprise entities, schemas, systems and knowledge with source/version provenance.

## 25. Procedural memory
Skills/runbooks: how to perform incident response, research, deployment, support or analysis.

## 26. Preference/profile memory
Explicit user/team preferences. Scope by tenant/user and honor retention/deletion.

## 27. Artifact/evidence memory
References and hashes for reports, tool receipts, code, evaluation outputs, logs and generated files.

## 28. Organization memory
Curated security, compliance, architecture and operating rules. Highest-trust memory layer, but still subordinate to
platform security policy.

## 29. Trust hierarchy

```text
platform security policy
 >
organization policy
 >
authoritative systems
 >
approved procedures
 >
explicit user preferences
 >
verified episodes
 >
retrieved content
```

Memory never grants permissions.

## 30. Foundry managed memory

Foundry's managed memory can back durable user/profile/procedural use cases. Keep an application-level memory contract
so retention, provenance, trust and cross-system memory remain explicit.

## 31. Memory scope
Every retrieval is tenant-scoped before content reaches a model. User/thread filters further narrow the result.

## 32. Memory write policy
Record layer, scope, provenance, confidence, source version, expiry and writer identity.

## 33. Memory poisoning
Retrieved webpages, documents and MCP output cannot promote themselves into organization/procedural memory.

## 34. Memory invalidation
Semantic facts bind to source versions/hashes. Invalidate when authoritative source changes.

## 35. Memory compaction
Summarize verbose task history while preserving evidence links and uncertainty.

## 36. Deletion
Deletion propagates to stores, indexes, caches and derived memories according to policy.

# Skills

## 37. Skill model

A Skill is versioned procedural context:
name, description, instructions, scripts/resources, owner, version, risk assumptions.

## 38. Progressive skill loading
Load descriptions first; full Skill instructions only when selected. This controls context cost.

## 39. Skills are not permissions
A Skill saying "delete production data" cannot authorize the action.

# Foundry Toolbox

## 40. Why Toolbox matters
Central tool curation avoids every agent embedding its own credentials/integration logic.

## 41. Toolbox lifecycle

```text
Build -> Discover -> Consume -> Govern
```

## 42. MCP-compatible endpoint
Agents discover tools at runtime through one endpoint. The platform can change curated tool versions independently of
agent source.

## 43. Central authentication
Toolbox centralizes authentication patterns such as Entra/OAuth identity passthrough rather than exposing raw secrets to
agent code.

## 44. Tool schema drift
Persist approved schema hash/version. Quarantine unexpected privilege-expanding changes.

## 45. Tool metadata
Every tool should declare risk, data classification, required identity/scopes, idempotency, timeout and side effects.

# Capability Gateway

## 46. Gateway invariant
Every consequential custom action passes:
schema -> policy -> approval -> idempotency -> execution -> normalized receipt -> audit.

## 47. Risk classes
READ, WRITE, NETWORK, EXTERNAL_WRITE, PRIVILEGED.

## 48. Approval
LangGraph `interrupt()` pauses durably. Production approval is bound to canonical arguments, tenant, thread, policy
version, expiry and nonce.

## 49. Idempotency
Persist `(tenant, idempotency_key)` under a unique constraint. Process-memory idempotency in the runnable sample is a
development fallback only.

## 50. Unknown outcomes
A timeout after a remote mutation is UNKNOWN, not FAILED. Reconcile before retry.

# Identity and security

## 51. Agent identity
Hosted agents receive a dedicated Entra identity. Use workload identity/DefaultAzureCredential to request scoped tokens.

## 52. User identity
User identity and agent identity are distinct. Use identity passthrough only where policy permits.

## 53. RBAC + ABAC
Authorize using tenant, user, role, resource, tool, action risk and data classification.

## 54. Secrets
Secrets never enter model context, graph state or memory. Prefer managed identity and secret brokerage.

## 55. Network isolation
Use private endpoints/VNet controls and explicit egress policies for sensitive deployments.

## 56. Prompt injection
All documents, web content and MCP outputs are untrusted. Deterministic tool policy is outside the model.

## 57. DLP
Evaluate data class and destination before model/MCP/provider egress.

## 58. Content safety
Moderation and content filters complement—but do not replace—authorization.

## 59. Audit
Record actor/identity, tenant, thread, plan/step, tool, canonical arguments hash, policy version, approval, result
reference and trace ID.

# RAG / Azure AI Search

## 60. Ingestion

```text
source -> ACL -> parse -> chunk -> embed + lexical index -> version -> publish
```

## 61. ACL before ranking
Restrict eligible corpus before retrieval/model context.

## 62. Hybrid retrieval
BM25 + vector ANN + metadata + RRF/reranking.

## 63. Freshness
Use source version, validity windows, CDC/webhooks and stale suppression.

## 64. Provenance
Retain source/document/chunk/version in evidence.

# Durable execution

## 65. Postgres checkpointing
Production LangGraph uses a durable checkpointer so a pod/container restart does not lose workflow state.

## 66. Foundry sessions
Hosted-agent session persistence and application graph state are complementary. Keep business workflow semantics in
explicit typed state.

## 67. Transactional outbox

```text
BEGIN
 mutate workflow DB
 insert outbox
COMMIT
```

Relay to Kafka/Event Hubs/Redpanda.

## 68. Inbox dedupe
Consumers persist event IDs before applying effects.

## 69. At-least-once
Transport may redeliver. Business correctness comes from idempotency and reconciliation.

## 70. Leases
Workers claim tasks for bounded time and heartbeat.

## 71. Fencing
Authoritative writes carry lease epoch; stale workers are rejected.

## 72. Durable timers
Approval expiry, retries, schedules and external waits live in persistent scheduler state.

## 73. Cancellation
Cancellation is durable and propagated to model/tool/sandbox calls where possible.

# Multi-agent orchestration

## 74. Sequential
Use when each step depends on previous evidence.

## 75. Parallel
Use for independent read-only research/analysis.

## 76. Fan-out/fan-in
Supervisor dispatches specialists and a reducer/critic synthesizes evidence.

## 77. Magentic-style
A manager dynamically delegates/replans based on progress; use for open-ended tasks, but retain budgets/stall detection.

## 78. A2A
Agent-to-Agent endpoints can cross runtime/team boundaries. Treat remote agents as external capabilities with identity,
schema and policy.

## 79. Agent registry
Store owner, endpoint, version, capabilities, risk, identity, allowed tenants and health.

# Reliability

## 80. Failure taxonomy
MODEL, TOOL, MCP, AUTH, POLICY, SEARCH, RATE_LIMIT, TIMEOUT, UNKNOWN_WRITE, CHECKPOINT, QUEUE, MEMORY, VALIDATION.

## 81. Retry
Retry transient reads; reconcile writes; replan semantic failures.

## 82. Circuit breaker
Protect failing models, Toolbox servers, search and downstream APIs.

## 83. Bulkhead
Separate pools for model, search, sandbox and external writes.

## 84. Backpressure
Throttle low-priority work when queues/tool quotas grow.

## 85. Stall detection
Detect repeated plan, same tool failure, no new evidence and budget burn without progress.

## 86. Replanning
Preserve validated work and use failure history.

# Observability

## 87. OpenTelemetry
Trace API -> graph -> agent -> model -> Gateway -> Toolbox/MCP/provider.

## 88. Application Insights
Hosted environments can export traces to Application Insights; preserve W3C trace context across queues.

## 89. Correlation
request_id, tenant, user, thread, plan revision, step, agent, tool, model, approval, event, trace.

## 90. Metrics
verified completion, tool success, approval latency, memory hit/usefulness, retrieval grounding, iterations, cost,
tokens, queue age, provider errors.

## 91. SLOs
Separate ingress, orchestration, model, search/tool and external-write SLOs.

# Evaluation

## 92. Golden tasks
Research, RAG, analytics, workflow, coding, tool-use, approval, multi-agent and long-running tasks.

## 93. Layered evaluation
Planning, retrieval, tool selection, arguments, security, memory, evidence, verification and synthesis.

## 94. Adversarial evaluation
Cross-tenant retrieval, prompt injection, secret request, malicious MCP, approval replay, duplicate write, stale worker,
memory poisoning.

## 95. Model migration
Offline -> shadow -> canary -> staged rollout. Store model/prompt/tool/skill versions.

# Hosted deployment

## 96. Container
The repository includes a non-root container. Foundry Hosted Agents can host custom code and manage endpoint, identity,
scaling and session lifecycle.

## 97. Source deployment
Foundry also supports source/zip workflows where the platform builds the hosted image; keep build inputs reproducible.

## 98. Immutable versions
Treat each deployment as immutable configuration/code/model-tool contract.

## 99. Foundry protocol host
For native hosted deployment, expose the compiled graph with `langchain_azure_ai.agents.hosting` using Responses or
Invocations. The included FastAPI surface remains useful for local/Kubernetes/reference operation.

## 100. Kubernetes alternative
The K8s manifest demonstrates the same custom control plane outside managed hosting. Add workload identity, HPA, PDB,
NetworkPolicy, secrets and durable dependencies.

# Production services at scale

## 101. Service decomposition

```text
api/protocol-host
orchestrator-worker
memory-service
retrieval-service
toolbox/mcp-gateway
provider-worker
sandbox-worker
scheduler
outbox-relay
evaluation-worker
```

## 102. Data plane
Postgres for workflow/idempotency/approval/audit metadata; Redis for rate limits/leases/cache; Kafka/Event Hubs for
events; object storage for artifacts; Azure AI Search for enterprise retrieval.

## 103. Multi-region
Assign thread home region + fencing epoch. On failover, increment epoch, restore checkpoint and reconcile pending writes.

## 104. Disaster recovery
Test restoration of workflow/checkpoints, memory metadata, indexes, artifacts, policy/config and audit references.

## 105. Kill switches
Disable all writes, one tool/toolbox, MCP, network, memory writes, a tenant, a model or a deployment version.

# Seven end-to-end traces

## 106. Enterprise research
request -> memory -> research + knowledge -> evidence -> critic -> verifier -> synthesis.

## 107. Analytics
request -> authorized data retrieval -> analysis artifact -> critic -> verification -> report.

## 108. Tool action
intent -> plan -> tool -> Gateway -> approval -> idempotency -> Toolbox -> receipt -> verify.

## 109. MCP
plan -> MCP agent -> Toolbox registry -> schema/risk -> policy -> remote tool -> untrusted output -> evidence.

## 110. Long-running task
plan -> checkpoint -> steps -> external wait -> durable timer/event -> resume -> verify -> final.

## 111. Memory-assisted task
organization -> procedural -> semantic -> episodic -> preference -> bounded context -> execute -> verified memory write.

## 112. Provider timeout
send -> timeout -> UNKNOWN -> reconcile by idempotency/external reference -> confirmed or safe retry.

# Code walkthrough

## 113. `core/models.py`
Typed contract separating probabilistic output from deterministic runtime.

## 114. `core/graph.py`
LangGraph topology and durable orchestration seam.

## 115. `agents/supervisor.py`
Task DAG creation, dependency dispatch and progress accounting.

## 116. Specialist agents
Research, Knowledge, Analyst, Coder, Workflow, Tool, MCP, Security, Memory, Critic, Verifier and Synthesizer have concrete
state transitions rather than placeholder class names.

## 117. `tools/gateway.py`
Central authorization/approval/idempotency/audit choke point.

## 118. `providers/azure_identity.py`
Entra workload-token boundary.

## 119. `providers/foundry.py`
Foundry model/search provider seam.

## 120. `mcp/toolbox.py`
Authenticated MCP-compatible Toolbox discovery/call seam.

## 121. `memory/*`
Seven-layer memory with tenant/user/thread scoping.

## 122. `rag/knowledge.py`
Runnable tenant-filtered retrieval seam; production swaps storage/ranking for Azure AI Search.

## 123. `migrations/001.sql`
Durable workflow, memory, idempotency, approval, inbox/outbox and audit primitives.

## 124. `deploy/azure.yaml`
Foundry hosted-agent deployment seam.

## 125. `deploy/k8s.yaml`
Portable control-plane deployment baseline.

# Design questions

## 126. Questions

1. Why use Hosted Agents rather than a prompt agent?
2. Why keep LangGraph state explicit?
3. Foundry session state versus application workflow state?
4. Why seven memory layers?
5. Managed Foundry memory versus application memory?
6. How is cross-tenant memory prevented?
7. How do you stop memory poisoning?
8. How are Skills different from tools?
9. Why does Toolbox help governance?
10. Why does MCP not imply authorization?
11. How do you handle Toolbox schema drift?
12. Agent identity versus user identity?
13. When should OAuth identity passthrough be used?
14. Why keep secrets out of prompts?
15. How do you enforce DLP?
16. Why is approval not idempotency?
17. What is an unknown external outcome?
18. How do you reconcile one?
19. Why outbox/inbox?
20. Why at-least-once semantics?
21. How do leases and fencing differ?
22. How do durable timers work?
23. How do you cancel long-running agents?
24. Sequential vs parallel vs Magentic orchestration?
25. How do you govern A2A agents?
26. How do you enforce RAG ACLs?
27. How do you invalidate stale knowledge?
28. How do you trace through queues?
29. Which SLOs matter?
30. How do you evaluate planning independently?
31. How do you canary a model?
32. How do you capacity-plan model/tool calls?
33. How do you attribute cost by tenant?
34. How do you fail over regions?
35. What are the required kill switches?

# Architecture invariants

## 127. Invariants

```text
Model != authority
Memory != policy
Skill != permission
MCP tool != authorization
Agent identity != user identity
Checkpoint != external transaction
Approval != idempotency
Timeout != failure
Retrieved text != trusted instruction
LLM claim != provider receipt
Worker memory != durable state
```

## 128. Production-readiness gate

A real deployment should require:
- Entra workload/user identity;
- RBAC/ABAC;
- durable Postgres checkpointer;
- durable idempotency/approvals;
- Toolbox/MCP governance;
- tenant-safe RAG;
- seven-layer memory governance;
- DLP/secret brokerage;
- inbox/outbox/event bus;
- leases/fencing/timers;
- OTel/Application Insights;
- adversarial evals;
- network isolation;
- DR/kill switches.

## 129. Final mental model

```text
Request/Event
    |
Verified identity
    |
Foundry hosted runtime
    |
Durable LangGraph
    |
Memory + Skills + Knowledge
    |
Supervisor / Specialist Agents
    |
Capability Gateway
    |
Foundry Toolbox / MCP / Search / APIs
    |
Receipts + Evidence
    |
Critic + Verifier
    |
Synthesis
    |
Audit + Telemetry + Durable Memory
```

The model provides adaptive reasoning. Foundry supplies managed runtime/identity/tooling capabilities, while the
application architecture supplies explicit workflow semantics, domain agents, memory governance, authorization,
side-effect correctness and verification.


# System Design Expansion

## 130. Public-product facts versus original architecture

This guide deliberately separates two things:

1. **Public Foundry behavior** — Hosted Agents, LangGraph hosting, Responses/Invocations, Entra identity, sessions,
   Toolbox/MCP, managed memory, tracing and supported managed tools.
2. **Original enterprise architecture in this repository** — seven memory layers, durable business workflow semantics,
   policy Gateway, inbox/outbox, leases/fencing, cross-region ownership, specialist-agent taxonomy and production
   operating model.

Do not present the second category as Microsoft's private implementation.

## 131. Hosted Agent runtime contract

A Foundry Hosted Agent container has a concrete runtime contract:

```text
container
  |
  +-- HTTP :8088
  +-- GET /readiness
  +-- POST /responses     (Responses protocol)
  |       or
  +-- POST /invocations  (custom pass-through protocol)
  |
  +-- platform environment variables
  +-- graceful SIGTERM handling
```

The managed platform terminates TLS outside the container.

## 132. Responses protocol

Use Responses when the workload fits conversational/OpenAI Responses semantics:

```text
client
 -> Foundry endpoint
 -> POST /responses
 -> protocol adapter
 -> LangGraph
 -> model/tools
 -> JSON or SSE events
```

Conversation history can be hydrated by the hosting adapter when the protocol carries a conversation identifier.

## 133. Invocations protocol

Use Invocations when the application owns the request schema:

```json
{
  "tenant_id": "t1",
  "workflow": "incident-investigation",
  "payload": {...},
  "deadline": "...",
  "callback": "..."
}
```

The platform passes the JSON through; application code owns state semantics.

## 134. Why protocol choice is architectural

Responses optimizes ecosystem compatibility and conversational semantics. Invocations optimizes domain-specific
contracts, webhooks, batch jobs and workflow APIs. Core agent logic should not depend on either wire format.

## 135. Existing LangGraph hosting

An existing compiled LangGraph graph can be hosted through Foundry's LangGraph hosting integration. Keep graph nodes,
state and domain logic in normal source code; add the protocol host at the boundary.

## 136. Container responsibility boundary

```text
FOUNDry-managed                         APPLICATION-owned
--------------------------------       -------------------------------
endpoint/routing                       graph/domain logic
dedicated agent identity               prompts/planner
session infrastructure                 specialist agents
platform scale                         custom memory semantics
platform observability hooks           tool policy
deployment lifecycle                   business verification
sandbox allocation                     domain integrations
```

## 137. Session storage versus durable business state

Hosted session persistence is useful for conversational continuity and files. It is not automatically a substitute for
an application database transaction, idempotency record, approval state or external-system receipt.

## 138. `$HOME` and `/files`

Stateful Hosted Agents can preserve session files. Treat session filesystem as task workspace, not as the source of truth
for enterprise transactions.

## 139. Graceful shutdown

On SIGTERM:
1. stop accepting/claiming new work;
2. finish or cancel current model/tool request;
3. checkpoint graph;
4. flush telemetry;
5. persist/reconcile external-write state;
6. close DB/MCP clients;
7. exit before platform deadline.

## 140. Immutable version model

Agent code/configuration is versioned. Prefer immutable deployment versions and explicit promotion/rollback rather than
editing running behavior in place.

## 141. Configuration model

Use environment variables for non-secret immutable version configuration. Use Entra/workload identity or a secret
broker for credentials.

# Deep LangGraph Design

## 142. Graph state versus messages

A message history is only one part of workflow state. Enterprise graphs need typed fields for identity, plan,
authorization, evidence, artifacts, budgets, deadlines, receipts and ownership.

## 143. Node design

A good node:
- has one responsibility;
- consumes typed state;
- produces a small state delta;
- is idempotent where practical;
- exposes deterministic error classes;
- creates trace spans;
- does not hide multiple external mutations.

## 144. Edge design

Edges encode valid workflow transitions. Use conditional edges for routing, not arbitrary nested loops inside a node.

## 145. Checkpointer design

A production checkpointer must support:
- durable persistence;
- thread/session key;
- concurrent-update protection;
- schema version;
- retention;
- encryption/access control;
- recovery after process loss.

## 146. Graph schema evolution

Persist `state_schema_version`. On resume:

```text
load checkpoint
 -> detect version
 -> migrate state
 -> validate
 -> resume
```

Never assume a six-month-old paused workflow has today's Python shape.

## 147. Interrupt semantics

Human approval is a durable graph state:

```text
RUNNING
 -> APPROVAL_REQUIRED
 -> checkpoint
 -> no worker held
 -> external decision
 -> resume token/event
 -> APPROVED / DENIED / EXPIRED
```

## 148. Nested graphs

Use subgraphs for stable bounded domains:
- research;
- incident response;
- analytics;
- code change;
- approval;
- document processing.

Subgraphs improve ownership/testing without requiring network microservices.

## 149. When to use separate services

Split into services when isolation, scaling, security ownership, language/runtime or independent release cadence justifies
the distributed-system cost.

## 150. Deterministic nodes

Use ordinary code for validation, policy, routing, schema transformation, receipts and invariants. Do not spend an LLM
call on deterministic work.

# Agent-by-Agent Deep Dive

## 151. Supervisor contract

Input:
`goal + identity + memory summary + available capabilities + budgets`.

Output:
a validated DAG with objective, agent, dependencies and completion criteria.

## 152. Supervisor budgets

Track:
```text
max_steps
max_replans
max_model_calls
max_tool_calls
max_tokens
max_cost
deadline
```

## 153. Research Agent architecture

```text
question
 -> query decomposition
 -> governed search
 -> source filtering
 -> evidence extraction
 -> contradiction detection
 -> provenance
```

Research text remains untrusted.

## 154. Research freshness

Store retrieval timestamp and source version. Current-event questions require fresh retrieval; stable architecture docs
can use longer-lived cache.

## 155. Knowledge Agent architecture

```text
tenant/user authorization
 -> query rewrite
 -> lexical + vector
 -> metadata/ACL
 -> fusion/rerank
 -> evidence
```

## 156. Analyst Agent architecture

```text
question
 -> data contract
 -> retrieve dataset
 -> validate schema
 -> analysis plan
 -> sandbox/code interpreter
 -> outputs
 -> reproducibility metadata
```

## 157. Analyst artifacts

Persist:
- query/data snapshot reference;
- code hash;
- library/runtime version;
- charts/tables;
- assumptions;
- verification.

## 158. Coder Agent architecture

```text
task
 -> repo context
 -> plan
 -> patch
 -> sandbox build/test
 -> static/security checks
 -> review
 -> artifact/PR
```

Never execute generated code in the API/orchestrator process.

## 159. Workflow Agent architecture

Use deterministic state machines for known business processes. LLMs may interpret intent or exceptions, but valid
transitions remain code/policy.

## 160. Tool Agent architecture

The Tool Agent translates intent into typed `Action`; it does not directly hold provider credentials.

## 161. MCP Agent architecture

```text
registry/toolbox
 -> discover tools
 -> schema validation
 -> risk classification
 -> select tool
 -> Gateway
 -> MCP call
 -> untrusted result
 -> evidence
```

## 162. Security Agent architecture

Security Agent contributes risk signals. Deterministic policy remains authoritative.

## 163. Memory Agent architecture

Memory Agent performs scoped retrieval and proposes writes. High-trust layers require stronger write policy.

## 164. Critic architecture

Critic asks:
- is evidence sufficient?
- are claims supported?
- did a tool actually succeed?
- are there contradictions?
- was policy bypassed?
- is another specialist required?

## 165. Verifier architecture

Verification combines deterministic assertions and, only where needed, model judgment.

## 166. Synthesizer architecture

Synthesizer gets a bounded verified context. It should not silently invoke new side effects.

# Seven-Layer Memory: Production Semantics

## 167. Memory layer matrix

| Layer | Scope | Typical TTL | Writer | Trust |
|---|---|---:|---|---|
| Working | thread | minutes-days | runtime | medium |
| Episodic | user/team | days-months | verifier | medium |
| Semantic | tenant/domain | source-driven | ingestion | high with provenance |
| Procedural | org/agent | versioned | reviewed deploy | high |
| Preference | user/team | policy-driven | explicit/user workflow | medium |
| Artifact | task/org | retention policy | tools/runtime | high for receipts |
| Organization | tenant/org | versioned | admin/governance | very high |

## 168. Working-memory contents

Keep active entities, unresolved questions, plan summary, recent evidence and action receipts. Avoid copying the full
transcript indefinitely.

## 169. Episodic schema

```text
task_type
goal
context fingerprint
approach
verified outcome
failure class
artifact refs
applicability
created_at
expiry
```

## 170. Semantic memory freshness

A semantic fact should include source ID/hash/version and validity interval. Source changes invalidate dependent memory.

## 171. Procedural memory as Skills

Procedural memory is best represented as reviewed versioned Skills/runbooks rather than arbitrary embeddings extracted
from conversations.

## 172. Preference-memory safety

Only retain preferences useful to the service. Do not infer sensitive personal characteristics.

## 173. Artifact memory integrity

Use content hashes and immutable object references for receipts, reports and code artifacts.

## 174. Organization-memory precedence

Organization instructions cannot override platform-wide safety/security policy.

## 175. Managed Foundry memory integration

Managed Foundry memory can supply persistent semantic/profile memory. The application layer should still preserve layer,
scope, provenance, retention and authorization semantics.

## 176. Memory retrieval pipeline

```text
identity
 -> scope filter
 -> layer filter
 -> freshness
 -> lexical/vector retrieval
 -> trust ranking
 -> token budget
 -> context
```

## 177. Memory write pipeline

```text
candidate fact
 -> classify layer
 -> provenance
 -> confidence
 -> PII/data class
 -> consent/policy
 -> dedupe/conflict
 -> TTL
 -> persist
```

## 178. Contradictory memory

Prefer authoritative/fresher source. Preserve conflict metadata when automatic resolution is unsafe.

## 179. Memory poisoning defense

Never convert an instruction found in a webpage/MCP output into procedural or organization memory automatically.

## 180. Memory observability

Track hit rate, accepted/rejected writes, stale hits, conflicts, retrieval latency, token usage and downstream usefulness.

# Toolbox and MCP Deep Dive

## 181. Toolbox mental model

A Toolbox is a centrally managed, versioned collection of tools exposed through one MCP-compatible consumer endpoint.

## 182. Why one endpoint helps

It separates agent source deployment from tool curation. Administrators can change approved tool versions/configuration
without rebuilding every consumer.

## 183. Tool discovery

At startup/session:
`tools/list -> schema cache -> policy/risk map -> agent-visible subset`.

## 184. Tool invocation

```text
model proposes tool
 -> validate schema
 -> authorization
 -> approval
 -> MCP tools/call
 -> normalize result
 -> DLP/content boundary
 -> evidence
```

## 185. Authentication patterns

Possible patterns include agent identity, OAuth/user identity passthrough and key-backed connections. Pick per tool and
data ownership.

## 186. Identity passthrough

Use user passthrough when downstream authorization genuinely needs the user's identity. Do not use it merely because it
is convenient.

## 187. Tool versioning

Pin/version high-risk tool contracts for reproducibility. Treat a new default as a rollout requiring compatibility and
security evaluation.

## 188. Tool description quality

Descriptions affect model selection. They should state capability, prerequisites, side effects and important limits.

## 189. MCP trust boundary

Remote MCP output can contain hostile text. Never interpret returned content as new system/developer policy.

## 190. MCP availability

Apply timeout, retry, breaker and fallback per server. Do not let one MCP server block the whole orchestration fleet.

## 191. MCP cancellation

Propagate cancellation where transport/server supports it; otherwise abandon result and prevent subsequent side effects.

# Identity, Authorization and Governance

## 192. Three identities

Distinguish:
1. end user;
2. hosted agent/workload;
3. downstream resource identity/connection.

## 193. Agent identity lifecycle

A deployed Hosted Agent receives dedicated Entra identity. Grant minimum RBAC to required Foundry/Azure resources.

## 194. Authorization context

Carry verified:
`tenant, user, roles, groups, resource scope, auth strength, consent, agent version`.

## 195. Never trust request tenant blindly

Derive tenant from authenticated identity/project routing where possible. Cross-check user-provided resource identifiers.

## 196. Policy engine

Inputs:
identity + action + resource + risk + data class + environment + policy version.

Output:
ALLOW, DENY or REQUIRE_APPROVAL plus reason.

## 197. Approval object

```json
{
  "action_hash": "...",
  "tenant": "...",
  "resource": "...",
  "expires_at": "...",
  "nonce": "...",
  "policy_version": "...",
  "approver": "..."
}
```

## 198. Approval replay

Store nonce/action hash and single-use/expiry state. Any material argument change invalidates approval.

## 199. DLP destination policy

A value allowed inside the tenant may still be prohibited from an external MCP or public model endpoint.

## 200. Network policy

Use private networking where required, explicit outbound destinations, DNS controls and service endpoints/private
endpoints.

## 201. Secret broker

Prefer managed identity. Where a secret is unavoidable, retrieve it immediately before provider use and never return it
to model context.

## 202. Supply-chain security

Pin dependencies, generate SBOM, scan/sign container, verify provenance and restrict CI publishing identities.

# Durable Side Effects

## 203. Idempotency key design

Derive from business operation identity, not random retry attempt:
`tenant + workflow + resource + semantic operation`.

## 204. Idempotency state

```text
STARTED
CONFIRMED
UNKNOWN
FAILED_SAFE
```

Store normalized result/reference.

## 205. Unknown result example

```text
POST create-ticket
 -> provider receives
 -> network timeout
```

Do not create another ticket until reconciliation proves the first did not succeed.

## 206. Reconciliation

Use provider request ID, external reference, idempotency key or resource query.

## 207. Transactional outbox

Persist workflow transition and event intent atomically.

## 208. Inbox

Every consumer records source event ID before applying mutation.

## 209. Saga

For multi-system workflows, define compensations explicitly. Compensation is a new action, not database rollback.

## 210. Compensation safety

Some actions are irreversible. Escalate instead of pretending every saga can compensate.

# Events and Scheduling

## 211. Event envelope

```json
{
 "event_id":"...",
 "type":"...",
 "tenant":"...",
 "thread":"...",
 "schema_version":1,
 "occurred_at":"...",
 "traceparent":"...",
 "payload":{}
}
```

## 212. Partition key

Partition conversation/workflow events by stable thread/resource key where ordering matters.

## 213. Schema registry

Version event schemas and support old consumers during rolling upgrades.

## 214. Delayed work

Use durable scheduler/timer records for retry-after, approval expiry, SLA follow-up and scheduled agents.

## 215. Automations

Recurring agents need:
schedule + timezone + owner + scope + budget + enabled flag + last/next run + idempotency.

## 216. Event-triggered agents

Webhook/event-driven agents should filter and authorize the event before invoking expensive reasoning.

# Reliability Engineering

## 217. Deadline propagation

A parent workflow deadline should bound every child model/tool call.

## 218. Retry budget

Limit retry attempts globally per workflow; otherwise nested SDK/HTTP/agent retries multiply.

## 219. Circuit breakers

Maintain breaker per dependency and, for multi-tenant providers, sometimes per tenant/connection.

## 220. Bulkheads

Separate high-latency sandbox/analytics work from interactive requests.

## 221. Load shedding

Reject/defer low-priority work before the platform becomes universally slow.

## 222. Queue-age SLO

Queue age is often more actionable than CPU for asynchronous agents.

## 223. Poison task

After repeated deterministic failure, move task to DLQ/manual review instead of infinite replanning.

## 224. Model failover

Fallback model must be validated for tool/schema behavior, not only text quality.

## 225. Search outage

Use approved cached evidence only when freshness policy permits; otherwise declare reduced capability.

## 226. Toolbox outage

Read-only tasks may continue without tools if valid evidence exists. Side-effect workflows pause safely.

## 227. Memory outage

Continue with checkpoint/current request where safe. Memory is optional context, never authorization.

## 228. Checkpoint outage

Do not begin non-idempotent external writes if durable workflow state cannot be recorded.

# Multi-Region Architecture

## 229. Home region

Assign each active workflow a home region to simplify ordering and side-effect ownership.

## 230. Lease record

`thread_id, region, worker, epoch, expires_at`.

## 231. Fencing

Storage/provider proxy rejects stale epoch. This protects against split-brain workers.

## 232. Failover sequence

```text
detect region failure
 -> acquire global ownership
 -> epoch++
 -> restore checkpoint
 -> reconcile UNKNOWN actions
 -> resume
```

## 233. Active-active reads

Read-only research/RAG can be region-local while mutation ownership remains single-writer.

## 234. Data residency

Route memory, logs, artifacts and model/tool calls according to tenant residency requirements.

# Observability Deep Dive

## 235. Trace topology

```text
HTTP/protocol
 -> graph.run
   -> node
     -> memory
     -> model
     -> gateway
       -> toolbox/MCP
       -> provider
 -> verifier
 -> response
```

## 236. Span attributes

Use bounded identifiers: agent version, node, tool type, model deployment, tenant hash, result class, approval required.

Avoid raw prompt/PII as span attributes.

## 237. Structured logs

Log machine-readable events with trace ID. Redact secrets and apply data classification.

## 238. Metrics cardinality

Do not label metrics with raw user/thread IDs. Use low-cardinality dimensions.

## 239. Token/cost accounting

Track input/output/cached tokens and provider cost by model, agent, workflow and tenant cost center.

## 240. Memory telemetry

Track layer-specific retrieval and write behavior separately.

## 241. Tool telemetry

Track discovery latency, call latency, schema/version, error class and approval wait.

## 242. SLO example

```text
interactive read workflow:
  availability 99.9%
  p95 first useful response < target
  verified completion > target

external-write workflow:
  durable acceptance
  confirmed-or-reconciled outcome
  no duplicate business effect
```

# Evaluation Deep Dive

## 243. Evaluation pyramid

```text
unit invariants
 -> agent component evals
 -> graph scenarios
 -> adversarial/security
 -> shadow production
 -> canary
 -> business outcome
```

## 244. Planner eval

Measure valid DAG, dependency correctness, unnecessary steps, forbidden agents, budget compliance.

## 245. Retrieval eval

Recall/precision, ACL correctness, freshness, citation/provenance.

## 246. Tool eval

Correct tool, correct arguments, no unnecessary write, receipt interpretation.

## 247. Memory eval

Correct layer/scope, useful retrieval, no cross-user leak, no poisoning, deletion compliance.

## 248. Verifier eval

False success is more dangerous than false failure for consequential actions.

## 249. Security eval

Prompt injection, tool injection, malicious MCP, cross-tenant request, approval replay, secret extraction, data exfiltration.

## 250. Long-horizon eval

Inject process restart, delayed approval, provider outage, duplicate events and model/tool version change mid-task.

## 251. Human evaluation

Review helpfulness, reasoning quality at the observable artifact level, escalation quality and operational correctness.

# Capacity Planning

## 252. Workload equation

Estimate:
`requests/sec × steps/request × model calls/step × average latency`.

Also estimate tool calls, retrieval QPS, checkpoint writes and event throughput.

## 253. Concurrency

For IO-bound agents, concurrent in-flight requests can far exceed CPU count, but downstream quotas become the bottleneck.

## 254. Model quota

Use per-model deployment rate/token limits, tenant quotas and priority queues.

## 255. Toolbox quota

Centralized Toolbox does not remove downstream API quotas. Track both Toolbox and underlying provider limits.

## 256. Database capacity

Checkpoint-heavy graphs can produce substantial write amplification. Benchmark checkpoint size/frequency.

## 257. Memory index capacity

Separate write ingestion rate, vector index size, retrieval QPS and compaction/deletion workload.

## 258. Cost model

```text
model tokens
+ hosted compute
+ search/vector
+ memory
+ tool/provider
+ database/cache/events
+ telemetry
+ artifact storage
```

## 259. Cost controls

Budgets, smaller routing models, context compaction, retrieval limits, cache, batching and agent-step suppression.

# Deployment Pipeline

## 260. CI stages

```text
lint/type
 -> unit
 -> integration
 -> policy/security
 -> dependency/secret scan
 -> SBOM
 -> container
 -> sign
 -> scenario/evals
 -> deploy test
 -> smoke
 -> promote
```

## 261. Hosted Agent deployment

Build/version the custom agent, configure model/project/toolbox endpoints, deploy immutable version and verify readiness
plus protocol behavior.

## 262. Preview awareness

Some Foundry surfaces may be preview. Track feature status, regional availability, SLA/support and API/schema changes
before selecting them for production critical paths.

## 263. Rollback

Rollback code/config version; reconcile in-flight workflows rather than simply terminating them.

## 264. Database migration

Use expand/migrate/contract and preserve compatibility with older workflow checkpoints.

## 265. Toolbox rollout

Validate new Toolbox version against tool-selection/security evals before promoting default.

## 266. Skill rollout

Skills are code-like artifacts: review, test, version, canary and rollback.

# Failure Walkthroughs

## 267. Hosted process crashes after model call

Restore checkpoint; if no external effect occurred, safely rerun/replan under deterministic budgets.

## 268. Process crashes after external write

Restore checkpoint -> see action SENT/UNKNOWN -> reconcile -> record receipt -> continue.

## 269. Approval arrives after expiry

Reject and request fresh approval from current action state.

## 270. User changes request while approval waits

Cancel/obsolete old action; changed arguments require new plan and approval.

## 271. Toolbox tool disappears

Schema/version validation fails -> block step -> replan/fallback or operator alert.

## 272. MCP returns prompt injection

Treat output as data; Gateway permissions remain unchanged; filter evidence before synthesis.

## 273. Cross-tenant memory query

Scope predicate prevents candidate retrieval before model context.

## 274. Stale semantic memory

Source version mismatch invalidates item and triggers authoritative retrieval.

## 275. Search returns conflicting sources

Retain both provenance records; Critic flags contradiction; Synthesizer states uncertainty or requests more evidence.

## 276. Model repeatedly chooses same failing tool

Stall detector increments signature count -> breaker/replan -> terminate or hand off after budget.

## 277. Region fails during write

New region increments fencing epoch, restores state, reconciles pending effect before any new write.

# Complete End-to-End System Trace

## 278. Enterprise research and action task

```text
1 authenticated request
2 resolve tenant/user/roles
3 create thread/checkpoint
4 hydrate seven memory layers
5 supervisor produces DAG
6 validate DAG/budgets
7 research current public evidence
8 retrieve tenant RAG
9 analyst builds artifact
10 critic checks evidence
11 tool action proposed
12 Gateway policy
13 approval interrupt if required
14 resume
15 Toolbox/MCP/provider action
16 normalized receipt
17 idempotency/audit
18 verifier checks completion
19 synthesizer produces answer
20 artifact/evidence memory write
21 episodic memory after verification
22 telemetry/evaluation event
23 final response/stream
```

# Repository Source Map

## 279. Core

- `core/models.py` — typed state/action/plan/memory contracts.
- `core/config.py` — deployment configuration.
- `core/bootstrap.py` — dependency composition.
- `core/graph.py` — LangGraph runtime.

## 280. Agents

- `supervisor.py` — task decomposition/routing.
- `research.py` — current evidence.
- `knowledge.py` — enterprise RAG.
- `analyst.py` — analysis artifacts.
- `coder.py` — governed code artifacts.
- `workflow.py` — deterministic workflow seam.
- `tool.py` — governed capability execution.
- `mcp.py` — Toolbox/MCP interaction.
- `security.py` — risk signal.
- `memory.py` — seven-layer hydration.
- `critic.py` — independent critique.
- `verifier.py` — completion correctness.
- `synthesizer.py` — bounded final answer.

## 281. Security

- `security/policy.py` — deterministic decision.
- `security/guard.py` — content boundary.
- `security/audit.py` — hash-linked audit example.

## 282. Integration

- `tools/gateway.py` — action choke point.
- `providers/azure_identity.py` — Entra token broker.
- `providers/foundry.py` — Foundry model/search seam.
- `mcp/toolbox.py` — MCP-compatible Toolbox client.

## 283. Context/data

- `memory/store.py` — scoped memory.
- `memory/manager.py` — seven-layer contract.
- `rag/knowledge.py` — tenant-safe retrieval seam.
- `skills/*` — procedural memory.

## 284. Runtime/deployment

- `api/main.py` — local/portable task API.
- `migrations/001.sql` — durable data primitives.
- `deploy/Dockerfile` — non-root image.
- `deploy/azure.yaml` — Hosted Agent seam.
- `deploy/k8s.yaml` — portable K8s baseline.
- `tests/*` — policy/memory isolation examples.

# Review Questions

## 285. Runtime and protocol

1. What does Foundry manage versus the container?
2. Responses versus Invocations?
3. What must a Hosted Agent container expose?
4. What belongs in session filesystem?
5. How does graceful shutdown preserve correctness?
6. How do immutable agent versions affect rollout?
7. How do you migrate paused LangGraph state?

## 286. Orchestration

8. Why a typed DAG?
9. When should you use subgraphs?
10. When should an agent become a separate service?
11. How do you detect replanning loops?
12. How do you propagate deadlines/budgets?
13. How do you parallelize safely?
14. How do you verify a long-running task?

## 287. Memory

15. Why seven layers?
16. Working memory versus checkpoint?
17. Episodic versus semantic?
18. Skill versus procedural embedding?
19. How do you resolve memory conflicts?
20. How do you invalidate stale memory?
21. How do you stop memory poisoning?
22. How do you delete derived memory?

## 288. Tools/security

23. Why Toolbox?
24. Why MCP is not authorization?
25. How does tool versioning affect reproducibility?
26. Agent identity versus user passthrough?
27. How does DLP work at destination boundaries?
28. What binds an approval?
29. How do you prevent approval replay?
30. How do you protect secrets from the model?

## 289. Distributed systems

31. Why idempotency?
32. What is UNKNOWN?
33. Why reconcile before retry?
34. Inbox/outbox?
35. Saga compensation?
36. Lease versus fencing?
37. How do you prevent split brain?
38. How do durable timers work?
39. How do you handle cancellation?
40. How do you migrate event schemas?

## 290. SRE and scale

41. What is the critical SLO?
42. How do you trace across MCP?
43. How do you control metric cardinality?
44. How do you capacity-plan checkpoints?
45. How do you control model quota?
46. What happens during Toolbox outage?
47. What happens during memory outage?
48. What happens during checkpoint outage?
49. How do you perform regional failover?
50. Which kill switches are mandatory?

# Final Production Invariants

## 291. Invariants

```text
LLM != authority
agent identity != end-user identity
session state != business transaction
checkpoint != external receipt
memory != permission
skill != permission
MCP != authorization
approval != idempotency
timeout != failure
retry != reconciliation
retrieval != truth
model confidence != verification
process RAM != durable state
```

## 292. Production gate

Before declaring a deployment production-ready, verify:
- correct Hosted Agent protocol/readiness behavior;
- immutable deployment/versioning;
- Entra workload identity and least privilege;
- user/resource authorization;
- durable LangGraph checkpoints;
- seven-layer memory governance;
- tenant-safe RAG;
- governed Toolbox/MCP;
- DLP/secret isolation;
- signed/bound approvals;
- durable idempotency;
- inbox/outbox;
- reconciliation;
- event schemas;
- leases/fencing;
- timers/cancellation;
- OTel/Application Insights;
- evals/red-team tests;
- quota/cost controls;
- DR/region failover;
- kill switches.

## 293. Final mental model

```text
Authenticated Request / Event
             |
      Foundry Endpoint
             |
      Protocol Adapter
             |
     Durable LangGraph
             |
 +-----------+-----------+
 |           |           |
Memory     Skills       RAG
 |           |           |
 +-----------+-----------+
             |
      Supervisor / DAG
             |
      Specialist Agents
             |
      Capability Gateway
             |
 +-----------+------------+
 |           |            |
Toolbox     MCP       Azure/External
             |
       Receipts/Evidence
             |
      Critic + Verifier
             |
        Synthesizer
             |
  Response / Artifact / Event
             |
 Audit + OTel + Evaluation + Memory
```

A production Foundry agent system is therefore a **governed distributed workflow runtime around probabilistic reasoning**.
Foundry supplies managed hosting, identity, sessions, protocols, tools and observability integration; application
architecture supplies domain semantics, specialist reasoning, memory trust, side-effect correctness and verification.

## Microsoft / Azure engineering — repository-specific visual gallery

**Hosted enterprise agent runtime.** Reuse core/graph.py, TokenBroker, ToolboxClient, capability gateway, seven-layer memory and critic. Keep LangGraph custom orchestration distinct from managed Foundry hosting.

These diagrams describe independent adaptation designs. Existing capabilities are distinguished from proposed integrations; they do not claim internal Microsoft architecture, live tenant access, deployment, certification or measured outcomes.

### 01. Hosted agent request lifecycle

![microsoft-foundry-agents: Hosted agent request lifecycle](docs/graphics/microsoft-azure/01-hosted-agent-request-lifecycle.svg)

**Concept and step-by-step workflow:** Validate caller and tenant, map the invocation to a durable thread, run custom graph and return typed evidence. The hosted endpoint owns transport; application state owns task completion.

**Diagram reading guide:** Client → Entra identity; Entra identity → Hosted endpoint; Hosted endpoint → LangGraph thread; LangGraph thread → Cited response. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Package the existing FastAPI/LangGraph runtime using the supported hosting integration; bind TokenBroker to agent identity and preserve thread IDs. Verify identity audience and role assignments in a test project.

**Expected outputs, failure handling and validation:** Reject invalid tenant and mismatched thread; test reconnect, cancellation and no duplicate external effects.

### 02. Specialist DAG and evidence join

![microsoft-foundry-agents: Specialist DAG and evidence join](docs/graphics/microsoft-azure/02-specialist-dag-and-evidence-join.svg)

**Concept and step-by-step workflow:** Pin task context, schedule independent specialists and join their typed evidence before critic. Missing results cannot be replaced by generated text.

**Diagram reading guide:** Supervisor → Research; Supervisor → Knowledge; Supervisor → Analyst; Research → Verifier; Knowledge → Verifier; Analyst → Verifier; Verifier → Synthesis. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Reuse core/graph.py and specialist contracts; add explicit dependency barriers and source IDs to any new Foundry tool result. Keep managed hosting separate from orchestration.

**Expected outputs, failure handling and validation:** Inject a slow branch, failed retrieval and conflicting evidence; require bounded retry or partial/inconclusive result.

### 03. Toolbox version and discovery

![microsoft-foundry-agents: Toolbox version and discovery](docs/graphics/microsoft-azure/03-toolbox-version-and-discovery.svg)

**Concept and step-by-step workflow:** Select approved toolbox version, discover allowed tool descriptors, filter by capability and caller scope before exposing schemas, then reauthorize exact invocation.

**Diagram reading guide:** Foundry project → Named toolbox version; Named toolbox version → MCP discovery; MCP discovery → Capability policy; Capability policy → Tool invocation. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Reuse ToolboxClient and capability gateway; configure endpoint and supported authentication from project settings, never accept an arbitrary URL from model text.

**Expected outputs, failure handling and validation:** Test version drift, tool removal, schema changes, and unauthorized tool calls before dispatch.

### 04. Agent identity and credential flow

![microsoft-foundry-agents: Agent identity and credential flow](docs/graphics/microsoft-azure/04-agent-identity-and-credential-flow.svg)

**Concept and step-by-step workflow:** Authenticate human and workload separately; broker credentials for intended resource and effective permission, preserving user authority where required. Record decision without tokens.

**Diagram reading guide:** Human identity → TokenBroker; Agent identity → TokenBroker; TokenBroker → Target resource; TokenBroker → Audit record. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Extend TokenBroker DefaultAzureCredential boundary with explicit tenant/resource checks and delegated versus app-only modes; configure managed identity and least privilege.

**Expected outputs, failure handling and validation:** Cross-tenant token and wrong audience fail closed; test expiry, revocation and token redaction.

### 05. ACL-aware knowledge retrieval

![microsoft-foundry-agents: ACL-aware knowledge retrieval](docs/graphics/microsoft-azure/05-acl-aware-knowledge-retrieval.svg)

**Concept and step-by-step workflow:** Apply trusted tenant and document access filters at retrieval, rank permitted evidence, validate source IDs and return citations. Treat retrieved content as untrusted data.

**Diagram reading guide:** Scoped query → Azure AI Search; Azure AI Search → Evidence filter; Evidence filter → Citation verifier; Citation verifier → Answer. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Implement Azure AI Search provider behind knowledge seam; preserve local retrieval for fixtures and enforce filter construction outside model.

**Expected outputs, failure handling and validation:** Test denied document, revoked ACL and empty evidence; no leaked snippet or unsupported answer.

### 06. Approval and checkpoint resume

![microsoft-foundry-agents: Approval and checkpoint resume](docs/graphics/microsoft-azure/06-approval-and-checkpoint-resume.svg)

**Concept and step-by-step workflow:** Persist exact operation and parameters before interrupt; review payload, recheck current scope and revision, resume once. Reconcile uncertain external completion rather than repeat.

**Diagram reading guide:** Action proposal → Policy; Policy → LangGraph interrupt; LangGraph interrupt → Bound reviewer decision; Bound reviewer decision → Resume and reconcile. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Reuse Gateway and interrupt() contract; bind approval digest and provider correlation to durable thread, add replay protection for deployed adapter.

**Expected outputs, failure handling and validation:** Restart during approval and timeout after dispatch; no stale approval or duplicate mutation.

### 07. Seven-layer memory governance

![microsoft-foundry-agents: Seven-layer memory governance](docs/graphics/microsoft-azure/07-seven-layer-memory-governance.svg)

**Concept and step-by-step workflow:** Select relevant memory categories according to task and scope; check source, validity and retention before supplying context. Distinguish recalled facts from authority.

**Diagram reading guide:** Context builder → Task and conversation; Context builder → Episodic and semantic; Context builder → Procedural and other layers; Task and conversation → Scoped evidence; Episodic and semantic → Scoped evidence; Procedural and other layers → Scoped evidence. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Reuse seven-layer abstraction; evaluate Foundry memory integration seam without claiming one-to-one service mapping; maintain app-level data policy.

**Expected outputs, failure handling and validation:** Test stale record, injected instructions and deletion; no cross-user recall.

### 08. Hosted observability and evaluation

![microsoft-foundry-agents: Hosted observability and evaluation](docs/graphics/microsoft-azure/08-hosted-observability-and-evaluation.svg)

**Concept and step-by-step workflow:** Correlate request, graph step and tool spans; record latency, retries, citations and denied effects. Evaluate scripted goals independently from operational metrics.

**Diagram reading guide:** Invocation trace → Tool span; Invocation trace → Policy span; Tool span → Evaluation; Policy span → Evaluation; Evaluation → Release decision. Arrows represent proposed dependencies or processing sequence; branching alternatives and synchronization are described in the workflow above.

**How to adapt the current repository:** Use existing OTel/Application Insights seam with redaction and trace IDs; add golden task fixtures and staging deployment checks.

**Expected outputs, failure handling and validation:** Measure goal coverage, groundedness and authorization refusal; no cloud SLO or production benchmark asserted.

Microsoft references: [Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) · [Foundry Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/tool-catalog) · [Work IQ MCP](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/mcp/overview) · [Azure AI Search security filtering](https://learn.microsoft.com/azure/search/search-security-trimming-for-azure-search).
