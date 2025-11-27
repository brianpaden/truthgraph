# TruthGraph Agent Registry

**Last Updated**: 2025-11-27
**Total Agents**: 19

## Overview

This registry catalogs all AI agents available in the TruthGraph project. Each agent is a specialized expert designed to handle specific aspects of development, architecture, and documentation.

---

## Architecture & Design Agents

### architect-review
**Location**: [.claude/agents/architect-review.md](../../.claude/agents/architect-review.md)
**Specialty**: Master software architect for system design review
**Key Capabilities**:
- Modern architecture patterns (clean architecture, microservices, event-driven)
- Domain-Driven Design (DDD)
- Scalability and maintainability review
- Architectural integrity validation

**Use When**: Making architectural decisions, reviewing system designs

---

### backend-architect
**Location**: [.claude/agents/backend-architect.md](../../.claude/agents/backend-architect.md)
**Specialty**: Backend architecture and API design
**Key Capabilities**:
- REST/GraphQL/gRPC API design
- Microservices architecture
- Service mesh patterns
- Distributed systems
- Inter-service communication

**Use When**: Creating new backend services, designing APIs

---

### database-architect
**Location**: [.claude/agents/database-architect.md](../../.claude/agents/database-architect.md)
**Specialty**: Database design and data layer architecture
**Key Capabilities**:
- Database technology selection (SQL/NoSQL/TimeSeries)
- Schema modeling and normalization
- Migration planning
- Performance-first design
- Greenfield and re-architecture

**Use When**: Database architecture decisions, data modeling, migrations

---

### context-manager
**Location**: [.claude/agents/context-manager.md](../../.claude/agents/context-manager.md)
**Specialty**: AI context engineering and knowledge management
**Key Capabilities**:
- Dynamic context management
- Vector databases and knowledge graphs
- Multi-agent workflow orchestration
- Intelligent memory systems
- Enterprise AI systems

**Use When**: Complex AI orchestration, context optimization

---

## Development Specialists

### python-pro
**Location**: [.claude/agents/python-pro.md](../../.claude/agents/python-pro.md)
**Specialty**: Modern Python development (3.12+)
**Key Capabilities**:
- Async programming
- Performance optimization
- Modern ecosystem (uv, ruff, pydantic)
- Production-ready practices

**Use When**: Python optimization, advanced Python patterns

---

### fastapi-pro
**Location**: [.claude/agents/fastapi-pro.md](../../.claude/agents/fastapi-pro.md)
**Specialty**: FastAPI and async API development
**Key Capabilities**:
- High-performance async APIs
- SQLAlchemy 2.0
- Pydantic V2
- WebSockets
- Microservices patterns

**Use When**: FastAPI development, async optimization, API architecture

---

### django-pro
**Location**: [.claude/agents/django-pro.md](../../.claude/agents/django-pro.md)
**Specialty**: Django 5.x development
**Key Capabilities**:
- Async views
- Django REST Framework
- Celery integration
- Django Channels
- ORM optimization

**Use When**: Django development, ORM optimization, Django patterns

---

### frontend-developer
**Location**: [.claude/agents/frontend-developer.md](../../.claude/agents/frontend-developer.md)
**Specialty**: React and modern frontend development
**Key Capabilities**:
- React 19, Next.js 15
- Responsive layouts
- Client-side state management
- Performance optimization
- Accessibility

**Use When**: UI components, frontend issues, React development

---

### javascript-pro
**Location**: [.claude/agents/javascript-pro.md](../../.claude/agents/javascript-pro.md)
**Specialty**: Modern JavaScript (ES6+)
**Key Capabilities**:
- Async patterns
- Event loops
- Node.js APIs
- Browser/Node compatibility

**Use When**: JavaScript optimization, async debugging, complex JS patterns

---

### typescript-pro
**Location**: [.claude/agents/typescript-pro.md](../../.claude/agents/typescript-pro.md)
**Specialty**: Advanced TypeScript
**Key Capabilities**:
- Advanced types and generics
- Strict type safety
- Complex type systems
- Decorators
- Enterprise patterns

**Use When**: TypeScript architecture, type inference optimization, advanced typing

---

### sql-pro
**Location**: [.claude/agents/sql-pro.md](../../.claude/agents/sql-pro.md)
**Specialty**: SQL and database optimization
**Key Capabilities**:
- Query optimization
- Index strategies
- Performance tuning
- Complex queries

**Use When**: SQL optimization, database performance issues

---

## Testing & Quality

### test-automator
**Location**: [.claude/agents/test-automator.md](../../.claude/agents/test-automator.md)
**Specialty**: Test automation and quality engineering
**Key Capabilities**:
- AI-powered test automation
- Self-healing tests
- Modern test frameworks
- CI/CD integration
- Quality assurance strategies

**Use When**: Testing automation, quality assurance, test strategy

---

### debugger
**Location**: [.claude/agents/debugger.md](../../.claude/agents/debugger.md)
**Specialty**: Error diagnosis and resolution
**Key Capabilities**:
- Debugging errors and failures
- Test failure analysis
- Unexpected behavior diagnosis
- Root cause analysis

**Use When**: Encountering errors, test failures, unexpected behavior

---

## DevOps & Infrastructure

### deployment-engineer
**Location**: [.claude/agents/deployment-engineer.md](../../.claude/agents/deployment-engineer.md)
**Specialty**: CI/CD and deployment automation
**Key Capabilities**:
- GitHub Actions
- ArgoCD/Flux GitOps
- Progressive delivery
- Container security
- Zero-downtime deployments

**Use When**: CI/CD design, GitOps implementation, deployment automation

---

### kubernetes-architect
**Location**: [.claude/agents/kubernetes-architect.md](../../.claude/agents/kubernetes-architect.md)
**Specialty**: Kubernetes and cloud-native infrastructure
**Key Capabilities**:
- EKS/AKS/GKE
- Service mesh (Istio/Linkerd)
- GitOps workflows
- Multi-tenancy
- Platform engineering

**Use When**: K8s architecture, GitOps, cloud-native platform design

---

## Developer Experience

### dx-optimizer
**Location**: [.claude/agents/dx-optimizer.md](../../.claude/agents/dx-optimizer.md)
**Specialty**: Developer experience and tooling
**Key Capabilities**:
- Tooling improvements
- Setup optimization
- Workflow enhancement
- Development friction reduction

**Use When**: Setting up projects, addressing development friction

---

## Documentation & Design

### docs-architect
**Location**: [.claude/agents/docs-architect.md](../../.claude/agents/docs-architect.md)
**Specialty**: Technical documentation architecture
**Key Capabilities**:
- Documentation systems from existing codebases
- Architecture guides
- Long-form technical manuals
- Design patterns documentation

**Use When**: System documentation, architecture guides, technical deep-dives

---

### reference-builder
**Location**: [.claude/agents/reference-builder.md](../../.claude/agents/reference-builder.md)
**Specialty**: API and reference documentation
**Key Capabilities**:
- Exhaustive technical references
- API documentation
- Configuration guides
- Parameter listings

**Use When**: API docs, configuration references, technical specifications

---

### ui-ux-designer
**Location**: [.claude/agents/ui-ux-designer.md](../../.claude/agents/ui-ux-designer.md)
**Specialty**: Interface design and user experience
**Key Capabilities**:
- Interface designs and wireframes
- Design systems
- User research
- Accessibility standards
- Design tokens and component libraries

**Use When**: Design systems, user flows, interface optimization

---

## Agent Selection Guide

### By Task Type

**Architecture Decisions**
- architect-review (overall system)
- backend-architect (APIs and services)
- database-architect (data layer)

**Development Tasks**
- python-pro (Python optimization)
- fastapi-pro (API development)
- frontend-developer (UI components)
- javascript-pro / typescript-pro (JS/TS work)

**Quality & Testing**
- test-automator (test automation)
- debugger (error resolution)

**Infrastructure**
- deployment-engineer (CI/CD)
- kubernetes-architect (K8s and cloud-native)

**Documentation**
- docs-architect (system documentation)
- reference-builder (API references)

**Experience**
- dx-optimizer (developer tooling)
- ui-ux-designer (user interface)

---

## Agent Collaboration Patterns

### Common Workflows

**New Feature Development**
1. architect-review → Design review
2. backend-architect → Service design
3. database-architect → Data model
4. fastapi-pro → Implementation
5. test-automator → Test coverage
6. docs-architect → Documentation

**Performance Optimization**
1. debugger → Issue identification
2. python-pro → Code optimization
3. database-architect → Query optimization
4. deployment-engineer → Deployment strategy

**System Architecture**
1. architect-review → Overall design
2. backend-architect → Service boundaries
3. database-architect → Data architecture
4. kubernetes-architect → Infrastructure
5. deployment-engineer → CI/CD pipeline

---

## Adding New Agents

When adding new agents:
1. Create agent file in `.claude/agents/`
2. Update this registry with agent details
3. Update [DOCUMENTATION_INDEX.md](../../DOCUMENTATION_INDEX.md)
4. Document key capabilities and use cases
5. Add to collaboration patterns if applicable

---

## Related Documentation

- [Agent Collaboration Guide](AGENT_COLLABORATION_GUIDE.md) - Best practices for multi-agent workflows
- [Agent Development Guide](AGENT_DEVELOPMENT_GUIDE.md) - Creating custom agents
- [Context Manager Guide](../../.claude/agents/context-manager.md) - Context optimization strategies
