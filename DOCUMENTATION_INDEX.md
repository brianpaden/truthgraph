# TruthGraph Documentation Index

**Last Updated**: 2025-11-27
**Version**: v0 (Phase 2 Complete)

## Quick Navigation

- [Project README](README.md) - Project overview and getting started
- [Planning Documentation](#planning-documentation) - Active planning and roadmap
- [Archive](#archive) - Completed work and historical documentation
- [Agent System](#agent-system) - AI agent definitions and workflows

---

## Planning Documentation

### Roadmap
- [planning/roadmap/](planning/roadmap/) - Version roadmaps (v0, v1, v2)

### Phase 2 (Current)
- [Handoffs](planning/phases/phase_2/handoffs/) - Feature handoff documents
  - [v0-1-dataset-testing-handoff.md](planning/phases/phase_2/handoffs/v0-1-dataset-testing-handoff.md)
  - [v0-2-performance-optimization-handoff.md](planning/phases/phase_2/handoffs/v0-2-performance-optimization-handoff.md)
  - [v0-3-validation-framework-handoff.md](planning/phases/phase_2/handoffs/v0-3-validation-framework-handoff.md)
  - [v0-4-api-completion-handoff.md](planning/phases/phase_2/handoffs/v0-4-api-completion-handoff.md)
  - [v0-5-documentation-handoff.md](planning/phases/phase_2/handoffs/v0-5-documentation-handoff.md)
  - [v0-6-health-monitoring-handoff.md](planning/phases/phase_2/handoffs/v0-6-health-monitoring-handoff.md)
  - [v0-phase2-completion-handoff-master.md](planning/phases/phase_2/handoffs/v0-phase2-completion-handoff-master.md) - Master handoff
  - [README.md](planning/phases/phase_2/handoffs/README.md) - Handoff split explanation

### Tasks and Technical Debt
- [planning/tasks/](planning/tasks/) - Active tasks and work items
- [planning/technical_debt/](planning/technical_debt/) - Technical debt tracking

---

## Archive

### Phase 1
- [Features](archive/phases/phase_1/features/)
  - [testing/](archive/phases/phase_1/features/testing/) - API test analysis
  - [debug/](archive/phases/phase_1/features/debug/) - Debug sessions
  - [FEVER/](archive/phases/phase_1/features/FEVER/) - FEVER dataset work

### Phase 2
- [Features](archive/phases/phase_2/features/)
  - [dataset-testing/](archive/phases/phase_2/features/dataset-testing/) - Dataset and testing implementations (Feature 1.x)
  - [performance/](archive/phases/phase_2/features/performance/) - Performance optimizations (Feature 2.x)
  - [validation/](archive/phases/phase_2/features/validation/) - Validation framework (Feature 3.x)
  - [api/](archive/phases/phase_2/features/api/) - API completion features (Feature 4.x)
  - [health-monitoring/](archive/phases/phase_2/features/health-monitoring/) - Health monitoring (Feature 6.x)
  - [misc/](archive/phases/phase_2/features/misc/) - Coordination and summary documents

### Implementation Reports
- [archive/implementation-reports/](archive/implementation-reports/) - Feature implementation reports and analyses

---

## Agent System

### Agent Definitions
- [.claude/agents/](\.claude/agents/) - Individual agent definition files (19 agents)
- [planning/agents/](planning/agents/) - Agent management documentation

### Key Agents
- **context-manager**: Dynamic context management specialist
- **docs-architect**: Documentation architecture and organization
- **backend-architect**: Backend system design
- **database-architect**: Database architecture
- **debugger**: Error diagnosis and resolution
- **frontend-developer**: React/Next.js development
- **test-automator**: Test automation specialist

For complete agent list, see [Agent Registry](planning/agents/AGENT_REGISTRY.md)

---

## Project Documentation

### Technical Documentation
- [docs/](docs/) - Technical documentation (Diátaxis framework)
  - [tutorials/](docs/tutorials/) - Learning-oriented guides
  - [how-to-guides/](docs/how-to-guides/) - Goal-oriented instructions
  - [reference/](docs/reference/) - Information-oriented references
  - [explanation/](docs/explanation/) - Understanding-oriented explanations

---

## Documentation Standards

### Naming Conventions
- **Handoffs**: `v{version}-{number}-{feature}-handoff.md` (e.g., `v0-1-dataset-testing-handoff.md`)
- **Completed Handoffs**: Add `-COMPLETED` suffix before archiving
- **Reports**: `{FEATURE_ID}_{TYPE}.md` (e.g., `FEATURE_3_2_IMPLEMENTATION_SUMMARY.md`)
- **General**: Use kebab-case for new documents

### Directory Organization
```text
planning/           # Active planning
├── agents/         # Agent management
├── phases/         # Phase-specific planning
├── roadmap/        # Version roadmaps
├── tasks/          # Active tasks
└── technical_debt/ # Technical debt

archive/            # Completed work
├── phases/         # Phase completions
│   └── phase_N/
│       └── features/
│           └── by-category/
└── implementation-reports/

docs/               # Technical docs
├── tutorials/
├── how-to-guides/
├── reference/
└── explanation/
```

---

## Version History

- **v0**: Foundation phase - Core API, dataset integration, validation framework
  - Phase 1: Initial API development and testing
  - Phase 2: Performance, validation, health monitoring ✓ Complete

- **v1**: Planned - Advanced features and scaling
- **v2**: Planned - Production optimization

---

## Contributing to Documentation

When adding new documentation:
1. Follow the naming conventions above
2. Place in appropriate directory (planning vs. archive)
3. Update this index if adding new categories
4. Use markdown format with clear headers
5. Include date and version information

For questions about documentation organization, see [DOCUMENTATION_STRUCTURE_ANALYSIS_AND_RECOMMENDATIONS.md](archive/implementation-reports/DOCUMENTATION_STRUCTURE_ANALYSIS_AND_RECOMMENDATIONS.md)
