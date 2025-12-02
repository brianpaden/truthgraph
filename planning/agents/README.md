# Agent Management Documentation

This directory contains documentation for managing and coordinating AI agents in the TruthGraph project.

## Quick Links

- **[AGENT_REGISTRY.md](AGENT_REGISTRY.md)** - Complete catalog of all 19 agents with capabilities and use cases
- **Agent Definitions**: See [.claude/agents/](../../.claude/agents/) for individual agent configuration files

## Purpose

AI agents are specialized experts that handle specific aspects of development. This directory provides:

1. **Registry**: Central catalog of all available agents
2. **Collaboration Patterns**: Guidelines for multi-agent workflows
3. **Best Practices**: Effective agent utilization strategies

## Key Agents by Category

### Architecture (4 agents)
- architect-review, backend-architect, database-architect, context-manager

### Development (7 agents)
- python-pro, fastapi-pro, django-pro, frontend-developer, javascript-pro, typescript-pro, sql-pro

### Quality (2 agents)
- test-automator, debugger

### Infrastructure (2 agents)
- deployment-engineer, kubernetes-architect

### Experience & Docs (4 agents)
- dx-optimizer, docs-architect, reference-builder, ui-ux-designer

## Quick Start

**Need help with a specific task?**

1. Check [AGENT_REGISTRY.md](AGENT_REGISTRY.md) to find the right agent
2. Review the agent's capabilities and use cases
3. Invoke the agent via Claude Code's Task tool
4. Refer to collaboration patterns for multi-agent workflows

## Agent Definition Files

Agent configuration files are stored in `.claude/agents/` and define:
- Agent capabilities and expertise
- Tools available to the agent
- Invocation patterns
- Proactive usage guidelines

For details on creating custom agents, see the Claude Code documentation.
