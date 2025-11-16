# Troubleshooting Documentation Summary

## Created Files

1. **c:\repos\truthgraph\docs\guides\troubleshooting\dev_environment.md** (24KB)
   - Comprehensive troubleshooting guide for developer environment setup
   - Covers all common workflow issues

2. **c:\repos\truthgraph\docs\guides\troubleshooting\index.rst**
   - Sphinx documentation index for troubleshooting section
   - Quick diagnostics reference

## Coverage Overview

### Common Development Workflow Errors Covered

#### 1. Environment Setup Issues (7 scenarios)
- Python version mismatch
- uv installation failures
- uv sync dependency resolution errors
- Missing ML dependencies (torch, sentence-transformers)
- Missing dev dependencies (pytest, ruff)
- Virtual environment activation confusion
- PATH configuration issues

#### 2. Task Runner Issues (5 scenarios)
- Task command not found
- Task command failures with verbose debugging
- Docker task failures (daemon not running)
- Task variable configuration
- Platform-specific task execution

#### 3. Docker Development Issues (8 scenarios)
- Container startup failures
- Volume mounting issues (code changes not reflecting)
- Network connectivity problems (API to database)
- Port conflicts (8000, 5432, 5000)
- Docker build failures
- Container resource exhaustion
- Docker Desktop configuration
- Build cache issues

#### 4. Database Setup Issues (6 scenarios)
- Migration failures (Alembic)
- pgvector extension missing
- Database connection errors
- Schema mismatches between code and database
- Database performance (missing indexes)
- Migration history out of sync

#### 5. ML Model Issues (4 scenarios)
- Model download failures (~520MB downloads)
- Model cache not persisting between restarts
- GPU not detected (NVIDIA setup)
- Out of memory errors during inference

#### 6. Testing Issues (4 scenarios)
- Tests not found (pytest discovery)
- Import errors in test suite
- Database integration test failures
- Parallel test execution issues (pytest-xdist)

#### 7. Platform-Specific Issues (12 scenarios)

**Windows (4 issues):**
- Path length limit errors
- Line ending issues (CRLF vs LF)
- WSL2 performance problems
- PowerShell execution policy

**Linux (3 issues):**
- Docker permission denied
- Volume permission issues
- Port conflicts with system services

**macOS (3 issues):**
- Docker Desktop not starting
- File watching issues (hot reload)
- M1/M2 ARM compatibility

## Key Features

### Copy-Paste Solutions
Every solution includes:
- Exact commands to run
- Expected output for verification
- Platform-specific variations (Windows/Linux/macOS)
- Step-by-step instructions

### Verification Commands
Each section includes commands to verify the fix:
```bash
python --version
uv --version
docker ps
task health:check
```

### Task Command References
All solutions reference specific task commands from Taskfile.yml:
- `task install` - Install dependencies
- `task dev` - Start development environment
- `task db:migrate` - Run database migrations
- `task logs:api` - View API logs
- `task reset` - Full reset
- `task ml:warmup` - Download ML models
- `task health:check` - System health status

### Cross-References
Links to related documentation:
- Quickstart guides
- Developer guide
- API reference
- Docker setup checklist
- Migration guide

## Quick Access Patterns

### Reset Procedures

**Soft Reset (keeps data):**
```bash
task down
task dev
```

**Full Reset (destroys data):**
```bash
task reset
task setup
task dev
task db:migrate
```

**Nuclear Option:**
```bash
task reset
task clean:docker:full
rm -rf .venv
task setup
task install
task dev
task db:migrate
```

### Diagnostic Collection
```bash
# System info
uv --version > debug.log
python --version >> debug.log
docker --version >> debug.log

# Service logs
docker-compose logs --tail=100 > docker.log

# Test output
task test:local 2>&1 | tee test.log
```

## System-Specific Notes

### Windows
- **WSL2 Required:** Docker Desktop must use WSL2 backend for performance
- **Path Issues:** Long path support must be enabled in registry
- **Line Endings:** Git should be configured with `core.autocrlf=false`
- **PowerShell:** May need execution policy changes
- **File Paths:** Use forward slashes or proper escaping in commands

### Linux
- **Docker Permissions:** User must be in docker group
- **Volume Ownership:** May need `chown` for `.volumes/` directory
- **System Services:** Check for port conflicts with PostgreSQL, etc.
- **File Limits:** Default ulimits are usually sufficient

### macOS
- **Docker Desktop:** Resource allocation in settings (8GB RAM, 4 CPU)
- **File Watching:** May need to increase kern.maxfiles
- **Apple Silicon:** Some images may need platform flag
- **Homebrew:** Preferred installation method for tools

## Common Error Patterns

### Import Errors
- Usually means dependencies not installed: `task install`
- Or virtual environment not being used: use `uv run` or task commands
- Or PYTHONPATH not set in container: check docker-compose.yml

### Connection Errors
- Database: Check `docker-compose ps postgres` → should be "healthy"
- API: Check `curl http://localhost:8000/health`
- Network: Check `docker network ls`

### Build Failures
- Clean cache: `task setup:clean`
- Check disk space: `docker system df`
- Network issues: try `--no-cache` build

### Migration Errors
- Check status: `task db:migrate:status`
- View history: `task db:migrate:history`
- Nuclear option: `task reset` (destroys data)

## Troubleshooting Workflow

1. **Identify the symptom** - Look at error message
2. **Find the section** - Use table of contents
3. **Read the solution** - Copy-paste commands
4. **Verify the fix** - Check expected output
5. **If still broken** - Check logs with task commands

## Integration with Existing Documentation

This troubleshooting guide complements:

- **README.md** - Quick start for first-time setup
- **docs/guides/quickstart/** - Detailed setup guides
- **docs/guides/developer-guide.md** - Development workflows
- **Taskfile.yml** - All available commands (task --list)

## Maintenance Notes

### When to Update

This guide should be updated when:
- New dependencies are added to pyproject.toml
- Docker configuration changes
- New services are added to docker-compose.yml
- Database migrations introduce breaking changes
- Common support issues arise

### Related Files

Monitor these files for changes:
- `pyproject.toml` - Dependencies
- `Taskfile.yml` - Available commands
- `docker-compose.yml` - Service configuration
- `.env.example` - Environment variables
- `alembic/versions/*.py` - Database migrations

## Testing the Documentation

Recommended testing approach:
1. Fresh clone of repository
2. Follow each troubleshooting scenario
3. Verify commands produce expected output
4. Test on all platforms (Windows, Linux, macOS)
5. Verify links and cross-references

## Total Error Scenarios Covered: 46

- Environment Setup: 7
- Task Runner: 5
- Docker: 8
- Database: 6
- ML Models: 4
- Testing: 4
- Platform-Specific: 12

## File Locations

```
docs/
└── guides/
    └── troubleshooting/
        ├── index.rst              # Sphinx index
        ├── dev_environment.md     # Main troubleshooting guide
        └── TROUBLESHOOTING_SUMMARY.md  # This file
```

## Command Reference Quick Sheet

```bash
# Environment
task install              # Install dependencies
python --version          # Check Python
uv --version             # Check uv

# Development
task dev                  # Start services
task down                # Stop services
task restart             # Restart all
task reset               # Full reset (destructive)

# Database
task db:migrate          # Run migrations
task db:migrate:status   # Check status
task shell:db            # Open psql

# Logs
task logs                # All logs
task logs:api            # API only
task logs:db             # Database only

# Testing
task test                # Run all tests
task test:local          # Run locally (no Docker)
task test:unit           # Unit tests only

# Health
task health:check        # Quick health check
task health:status       # Comprehensive status

# ML
task ml:warmup           # Download models
task gpu:check           # Check GPU

# Cleanup
task clean               # Clean caches
task clean:docker        # Clean Docker
task reset               # Nuclear option
```

## Success Metrics

This documentation is successful if:
- Developers can resolve 90% of common issues without external help
- Time to resolution is < 5 minutes for documented issues
- Each solution has clear verification steps
- Platform differences are clearly documented
- Commands are copy-paste ready
