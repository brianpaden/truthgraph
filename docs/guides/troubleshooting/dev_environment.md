# Developer Environment Troubleshooting Guide

## Table of Contents

1. [Environment Setup Issues](#environment-setup-issues)
2. [Task Runner Issues](#task-runner-issues)
3. [Docker Development Issues](#docker-development-issues)
4. [Database Setup Issues](#database-setup-issues)
5. [ML Model Issues](#ml-model-issues)
6. [Testing Issues](#testing-issues)
7. [Platform-Specific Issues](#platform-specific-issues)

---

## Environment Setup Issues

### Python Version Mismatch

**Symptom:** Error when running `uv sync` or `task install`

```
Error: Python 3.12 or higher is required
```

**Solution:**

1. Verify your Python version:

```bash
python --version
```

1. Install Python 3.12 if needed:

**Windows:**
```powershell
winget install Python.Python.3.12
```

**Linux/macOS:**
```bash
# Using pyenv (recommended)
pyenv install 3.12
pyenv global 3.12
```

1. Verify installation:

```bash
python --version
# Should output: Python 3.12.x
```

**Expected Output:**
```
Python 3.12.0 (or higher)
```

---

### uv Installation Issues

**Symptom:** `uv: command not found` or `task install` fails

**Solution:**

1. Install uv package manager:

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Linux/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

1. Verify installation:

```bash
uv --version
```

**Expected Output:**
```
uv 0.x.x
```

1. If PATH issues persist, add to your shell profile:

**Windows (PowerShell):**
```powershell
# Add to $PROFILE
$env:Path += ";$env:USERPROFILE\.local\bin"
```

**Linux/macOS:**
```bash
# Add to ~/.bashrc or ~/.zshrc
export PATH="$HOME/.local/bin:$PATH"
```

---

### uv Sync Failures

**Symptom:** `task install` fails with dependency resolution errors

```
error: Failed to resolve dependencies
```

**Solution:**

1. Clear uv cache:

```bash
uv cache clean
```

1. Remove existing virtual environment:

**Windows:**
```powershell
Remove-Item -Recurse -Force .venv
```

**Linux/macOS:**
```bash
rm -rf .venv
```

1. Re-run installation:

```bash
task install
```

**Verification:**
```bash
# Check that .venv was created
ls .venv

# Verify dependencies are installed
uv pip list
```

**Expected Output:**
```
✓ Dependencies installed in .venv
```

---

### Missing ML Dependencies

**Symptom:** Import errors when running ML services

```
ModuleNotFoundError: No module named 'torch'
ModuleNotFoundError: No module named 'sentence_transformers'
```

**Solution:**

1. Install ML extras explicitly:

```bash
uv sync --extra ml
```

1. Verify ML dependencies:

```bash
uv run python -c "import torch; print('PyTorch:', torch.__version__)"
uv run python -c "import sentence_transformers; print('OK')"
```

**Expected Output:**
```
PyTorch: 2.1.0+cpu
OK
```

**Note:** ML dependencies are ~3GB. First install may take 5-10 minutes.

---

### Missing Dev Dependencies

**Symptom:** Testing tools not available

```
ModuleNotFoundError: No module named 'pytest'
```

**Solution:**

1. Install dev extras:

```bash
uv sync --extra dev
```

1. Verify dev tools:

```bash
uv run pytest --version
uv run ruff --version
```

**Expected Output:**
```
pytest 7.4.3
ruff 0.1.6
```

---

### Virtual Environment Not Activated

**Symptom:** Commands fail with "module not found" despite successful installation

**Solution:**

TruthGraph uses `uv run` instead of activating the virtual environment directly. All task commands automatically use the virtual environment.

**Correct Usage:**
```bash
# Via task (recommended)
task test:local

# Direct with uv run
uv run pytest tests/

# DO NOT manually activate .venv
```

**Verification:**
```bash
# This should work without activation
uv run python -c "import truthgraph; print('OK')"
```

---

## Task Runner Issues

### Task Not Found

**Symptom:** `task: command not found`

**Solution:**

1. Install go-task:

**Windows:**
```powershell
winget install Task.Task
```

**Linux:**
```bash
sh -c "$(curl --location https://taskfile.dev/install.sh)" -- -d -b ~/.local/bin
```

**macOS:**
```bash
brew install go-task
```

1. Verify installation:

```bash
task --version
```

**Expected Output:**
```
Task version: v3.x.x
```

---

### Task Command Failures

**Symptom:** Task runs but command fails

```
task: Failed to run task "test": exit status 1
```

**Solution:**

1. Run task with verbose output:

```bash
task --verbose <task-name>
```

1. Check task definition in `Taskfile.yml`:

```bash
task --list
```

1. Run the underlying command directly to see full error:

**Example for `task test`:**
```bash
docker-compose exec api python -m pytest tests
```

**Common Issues:**

- Docker containers not running → Run `task dev` first
- Database not migrated → Run `task db:migrate`
- Missing test dependencies → Run `task install` with dev extras

---

### Docker Task Failures

**Symptom:** Docker-related tasks fail

```
task: Failed to run task "dev": Cannot connect to Docker daemon
```

**Solution:**

1. Verify Docker is running:

```bash
docker ps
```

1. If Docker is not running:

**Windows:**
```powershell
# Start Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

**Linux:**
```bash
sudo systemctl start docker
```

**macOS:**
```bash
open -a Docker
```

1. Wait for Docker to be ready:

```bash
# This should return without error
docker ps
```

**Expected Output:**
```
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

---

### Task Variables Not Working

**Symptom:** Task uses wrong Python or uv version

**Solution:**

1. Check task variables in `Taskfile.yml`:

```yaml
vars:
  PYTHON: python
  UV: uv
```

1. Override for your system:

**Windows (if python3 required):**
```bash
# Set in environment
$env:PYTHON = "python3"
task install
```

**Linux/macOS:**
```bash
export PYTHON=python3
task install
```

---

## Docker Development Issues

### Container Startup Failures

**Symptom:** `task dev` starts but containers fail

```
truthgraph-api exited with code 1
```

**Solution:**

1. Check container logs:

```bash
task logs:api
# Or for all services
task logs
```

1. Common startup issues:

**Database not ready:**
```bash
# Check database health
docker-compose ps postgres

# Should show "healthy" status
# If unhealthy, check logs
task logs:db
```

**Port conflicts:**
```bash
# Check if ports are already in use
# Windows:
netstat -ano | findstr :8000
netstat -ano | findstr :5432

# Linux/macOS:
lsof -i :8000
lsof -i :5432
```

**Solution for port conflicts:** Kill the process or change ports in `.env`

1. Rebuild containers if needed:

```bash
task down
task setup:clean
task setup
```

**Expected Output:**
```
✓ Services starting...
  PostgreSQL at localhost:5432
  API at http://localhost:8000
  Frontend (htmx) at http://localhost:5000
  API Docs at http://localhost:8000/docs
```

---

### Volume Mounting Issues

**Symptom:** Code changes not reflected in container

**Solution:**

1. Verify volume mounts in `docker-compose.yml`:

```yaml
volumes:
  - ./truthgraph:/app/truthgraph:ro
```

1. Restart containers to pick up volume changes:

```bash
task restart
```

1. For permission issues on Linux:

```bash
# Check ownership
ls -la .volumes/

# Fix permissions if needed
sudo chown -R $USER:$USER .volumes/
```

**Windows-specific:** Ensure WSL2 backend is enabled in Docker Desktop settings.

---

### Network Connectivity Issues

**Symptom:** API cannot connect to database

```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**

1. Verify network exists:

```bash
docker network ls | grep truthgraph
```

1. Check service connectivity:

```bash
# From API container
docker-compose exec api ping postgres

# Should resolve to database container
```

1. Verify DATABASE_URL in API container:

```bash
docker-compose exec api env | grep DATABASE_URL
```

**Expected Output:**
```
DATABASE_URL=postgresql+psycopg://truthgraph:changeme@postgres:5432/truthgraph
```

1. Restart network if needed:

```bash
task down
docker network prune
task dev
```

---

### Port Conflicts

**Symptom:** Container fails with "port already allocated"

```
Error: bind: address already in use
```

**Solution:**

1. Identify process using the port:

**Windows:**
```powershell
netstat -ano | findstr :8000
# Note the PID (last column)
taskkill /PID <pid> /F
```

**Linux/macOS:**
```bash
lsof -i :8000
# Kill the process
kill -9 <PID>
```

1. Or change port in `.env`:

```bash
# Edit .env file
API_PORT=8001
POSTGRES_PORT=5433
FRONTEND_PORT=5001

# Restart services
task restart
```

---

### Docker Build Failures

**Symptom:** `task setup` fails during image build

```
ERROR [builder 4/5] RUN apt-get update && apt-get install...
```

**Solution:**

1. Clear Docker build cache:

```bash
task setup:clean
```

1. If network issues during build:

```bash
# Retry build without cache
docker-compose build --no-cache --build-arg INCLUDE_DEV=1
```

1. For disk space issues:

```bash
# Clean up Docker system
task clean:docker:full

# Check available space
docker system df
```

**Expected Output (after successful build):**
```
✓ Setup complete! Run task dev to start services
```

---

### Container Resource Issues

**Symptom:** Containers crash or become unresponsive

**Solution:**

1. Check container resource usage:

```bash
docker stats
```

1. Increase Docker resources:

**Docker Desktop:**
- Settings → Resources
- Increase Memory to at least 8GB
- Increase CPU to at least 4 cores

1. Adjust memory limits in `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      memory: 4G  # Increase if needed
```

---

## Database Setup Issues

### Migration Failures

**Symptom:** `task db:migrate` fails

```
alembic.util.exc.CommandError: Can't locate revision identified by...
```

**Solution:**

1. Check current migration status:

```bash
task db:migrate:status
```

1. View migration history:

```bash
task db:migrate:history
```

1. If migrations are out of sync, reset database:

```bash
# DESTRUCTIVE: Removes all data
task reset
task setup
task dev
task db:migrate
```

**Expected Output:**
```
✓ Database migrations applied
```

1. Verify migrations were applied:

```bash
task shell:db
# In psql:
\dt
# Should show tables: claims, evidence, embeddings, nli_results, etc.
```

---

### pgvector Extension Missing

**Symptom:** Migration fails with vector extension error

```
ERROR: type "vector" does not exist
```

**Solution:**

1. Verify pgvector extension in database:

```bash
task shell:db
```

```sql
-- Check extension
SELECT * FROM pg_extension WHERE extname = 'vector';

-- Install if missing
CREATE EXTENSION IF NOT EXISTS vector;
```

1. If extension cannot be installed, ensure using correct image:

```yaml
# In docker-compose.yml
postgres:
  image: pgvector/pgvector:pg16  # Must use pgvector image
```

1. Rebuild database container:

```bash
task down
docker-compose up -d postgres
task db:migrate
```

---

### Connection Errors

**Symptom:** Cannot connect to database

```
psycopg.OperationalError: connection to server at "postgres" (xxx.xxx.xxx.xxx), port 5432 failed
```

**Solution:**

1. Verify database is healthy:

```bash
docker-compose ps postgres
```

**Expected State:** `Up (healthy)`

1. Check database logs:

```bash
task logs:db
```

1. Test connection manually:

```bash
# From host
psql -h localhost -p 5432 -U truthgraph -d truthgraph
# Password: changeme (default)

# Or using task
task shell:db
```

1. Verify DATABASE_URL format:

```bash
# Should use psycopg driver (not asyncpg) for non-async connections
DATABASE_URL=postgresql+psycopg://truthgraph:changeme@postgres:5432/truthgraph
```

---

### Schema Mismatches

**Symptom:** Database schema doesn't match models

```
sqlalchemy.exc.ProgrammingError: relation "embeddings" does not exist
```

**Solution:**

1. Check if migrations are current:

```bash
task db:migrate:status
```

1. Run pending migrations:

```bash
task db:migrate
```

1. If schema is corrupted, recreate from scratch:

```bash
# DESTRUCTIVE: Removes all data
task reset
task setup
task dev
task db:migrate
```

1. Verify schema matches migrations:

```bash
task shell:db
```

```sql
-- List all tables
\dt

-- Check table structure
\d embeddings
\d nli_results
\d verification_results
```

**Expected Tables:**
- claims
- evidence
- verdicts
- verdict_evidence
- embeddings
- nli_results
- verification_results

---

### Database Performance Issues

**Symptom:** Queries are slow

**Solution:**

1. Check for missing indexes:

```bash
task shell:db
```

```sql
-- Check indexes on embeddings
\d embeddings

-- Should have:
-- idx_embeddings_vector_cosine (IVFFlat)
-- idx_embeddings_tenant_id
-- idx_embeddings_entity
```

1. Verify vector index exists:

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'embeddings';
```

1. If indexes are missing, re-run migrations:

```bash
task db:migrate:down
task db:migrate
```

1. For large datasets, adjust IVFFlat lists parameter:

```sql
-- Recommended: lists = sqrt(total_rows)
-- For 10000 rows:
DROP INDEX IF EXISTS idx_embeddings_vector_cosine;
CREATE INDEX idx_embeddings_vector_cosine
ON embeddings
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

---

## ML Model Issues

### Model Download Failures

**Symptom:** First startup very slow or fails with download errors

```
OSError: Can't load model for 'sentence-transformers/all-MiniLM-L6-v2'
```

**Solution:**

1. Check model cache volume:

```bash
# Verify volume exists
docker volume ls | grep models

# Or check bind mount
ls .volumes/models/
```

1. Manually warmup models:

```bash
task ml:warmup
```

**Expected Output:**
```
✓ ML models warmed up and cached
```

1. If download fails due to network:

```bash
# Increase timeouts by setting environment variable
HF_HUB_DOWNLOAD_TIMEOUT=300 task ml:warmup
```

1. Verify models are cached:

```bash
ls .volumes/models/hub/
# Should see model files (~520MB total)
```

---

### Model Cache Issues

**Symptom:** Models download on every restart

**Solution:**

1. Verify volume persistence in `docker-compose.yml`:

```yaml
volumes:
  - ./.volumes/models:/root/.cache/huggingface
```

1. Check volume permissions:

```bash
ls -la .volumes/models/

# If permission denied, fix ownership
sudo chown -R $USER:$USER .volumes/
```

1. Verify cache directory inside container:

```bash
task shell
ls -la /root/.cache/huggingface/
```

---

### GPU Not Detected

**Symptom:** GPU support not working

```
CUDA available: False
Device: CPU
```

**Solution:**

1. Verify NVIDIA drivers:

```bash
nvidia-smi
```

1. Install NVIDIA Container Toolkit:

**Ubuntu:**
```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

1. Start with GPU compose file:

```bash
task dev:gpu
```

1. Verify GPU in container:

```bash
task gpu:check
```

**Expected Output:**
```
CUDA available: True
Device: NVIDIA GeForce RTX 3080
```

---

### Out of Memory Errors

**Symptom:** Container crashes during ML operations

```
RuntimeError: CUDA out of memory
```

**Solution:**

1. Reduce batch sizes:

```bash
# Edit .env
ML_BATCH_SIZE=16  # Reduce from 32

# Or use optimizer
task ml:optimize
```

1. For CPU, increase container memory:

```yaml
# In docker-compose.yml
deploy:
  resources:
    limits:
      memory: 6G  # Increase from 4G
```

1. Enable model optimization:

```python
# Models use fp16 on GPU, fp32 on CPU
# For CPU, you can reduce precision in settings
```

---

## Testing Issues

### Tests Not Found

**Symptom:** `task test` fails with no tests collected

```
collected 0 items
```

**Solution:**

1. Verify test discovery:

```bash
task test:collect
```

1. Check pytest configuration:

```bash
# View pyproject.toml pytest settings
cat pyproject.toml | grep -A 10 pytest
```

1. Run specific test file:

```bash
docker-compose exec api python -m pytest tests/unit/test_health.py -v
```

---

### Import Errors in Tests

**Symptom:** Tests fail with import errors

```
ModuleNotFoundError: No module named 'truthgraph'
```

**Solution:**

1. Ensure PYTHONPATH is set in container:

```bash
docker-compose exec api env | grep PYTHONPATH
```

**Expected:** `PYTHONPATH=/app`

1. Verify source code is mounted:

```bash
docker-compose exec api ls /app/truthgraph/
```

1. Reinstall package in dev mode:

```bash
docker-compose exec api pip install -e .
```

---

### Database Tests Failing

**Symptom:** Integration tests fail with database errors

**Solution:**

1. Ensure database is running and migrated:

```bash
task db:migrate:status
```

1. Check TEST_DATABASE_URL:

```bash
docker-compose exec api env | grep TEST_DATABASE_URL
```

1. Clean test data:

```bash
task data:clear
```

1. Run tests with fresh database:

```bash
task reset
task setup
task dev
task db:migrate
task test
```

---

### Parallel Test Failures

**Symptom:** Tests fail when run in parallel with pytest-xdist

```
database "truthgraph" is being accessed by other users
```

**Solution:**

1. Reduce parallel workers:

```bash
# Edit Taskfile.yml or run manually
docker-compose exec api python -m pytest tests -n 2  # Instead of auto
```

1. Use test isolation markers:

```python
# In test file
@pytest.mark.serial  # Run serially, not in parallel
def test_something():
    pass
```

---

## Platform-Specific Issues

### Windows-Specific Issues

**Issue 1: Path Length Limits**

**Symptom:** Build fails with "path too long" errors

**Solution:**
```powershell
# Enable long paths (requires admin)
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
  -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
```

**Issue 2: Line Ending Issues**

**Symptom:** Scripts fail with `\r\n` errors

**Solution:**
```bash
# Configure git to use LF
git config --global core.autocrlf false
git config --global core.eol lf

# Re-clone repository
```

**Issue 3: WSL2 Performance**

**Symptom:** Very slow file operations

**Solution:**
```powershell
# Enable WSL2 backend in Docker Desktop
# Settings → General → Use WSL2 based engine

# Store project in WSL filesystem, not Windows filesystem
# Move to \\wsl$\Ubuntu\home\user\projects\
```

**Issue 4: PowerShell Execution Policy**

**Symptom:** Cannot run scripts

**Solution:**
```powershell
# Check current policy
Get-ExecutionPolicy

# Set to RemoteSigned (requires admin)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### Linux-Specific Issues

**Issue 1: Permission Denied on Docker**

**Symptom:** `permission denied while trying to connect to Docker daemon`

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Re-login or run
newgrp docker

# Verify
docker ps
```

**Issue 2: Volume Permission Issues**

**Symptom:** Cannot write to `.volumes/` directory

**Solution:**
```bash
# Check ownership
ls -la .volumes/

# Fix ownership
sudo chown -R $USER:$USER .volumes/

# Or with specific UID
sudo chown -R 1000:1000 .volumes/
```

**Issue 3: Port Already in Use**

**Symptom:** System services conflict with TruthGraph ports

**Solution:**
```bash
# Check what's using port 5432
sudo lsof -i :5432

# If PostgreSQL is installed locally, stop it
sudo systemctl stop postgresql

# Or change port in .env
POSTGRES_PORT=5433
```

---

### macOS-Specific Issues

**Issue 1: Docker Desktop Not Starting**

**Solution:**
```bash
# Reset Docker Desktop
rm -rf ~/Library/Group\ Containers/group.com.docker
rm -rf ~/Library/Containers/com.docker.docker
rm -rf ~/.docker

# Reinstall Docker Desktop
brew install --cask docker
```

**Issue 2: File Watching Issues**

**Symptom:** Hot reload not working

**Solution:**
```bash
# Increase file watch limit
echo kern.maxfiles=65536 | sudo tee -a /etc/sysctl.conf
echo kern.maxfilesperproc=65536 | sudo tee -a /etc/sysctl.conf
sudo sysctl -w kern.maxfiles=65536
sudo sysctl -w kern.maxfilesperproc=65536
```

**Issue 3: M1/M2 ARM Issues**

**Symptom:** Build fails on Apple Silicon

**Solution:**
```bash
# Use platform flag
docker-compose build --platform linux/amd64

# Or add to docker-compose.yml
platform: linux/amd64
```

---

## Quick Reference

### Verification Commands

```bash
# Check all dependencies
python --version          # Should be 3.12+
uv --version             # Latest uv
task --version           # Latest go-task
docker --version         # Docker 20+
docker-compose --version # Compose v2+

# Check services
docker-compose ps        # All containers running
task health:check        # System health status
curl http://localhost:8000/health  # API health

# Check database
task shell:db
\dt                      # List tables
\dx                      # List extensions (should include vector)
```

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

**Clean Everything:**
```bash
task reset
task clean:docker:full
rm -rf .venv
task setup
task install
task dev
task db:migrate
```

---

## Getting Help

### Log Collection

When reporting issues, collect these logs:

```bash
# System info
uv --version > debug.log
python --version >> debug.log
docker --version >> debug.log
task --version >> debug.log

# Service logs
docker-compose logs --tail=100 > docker.log

# Database status
task db:migrate:status > db.log

# Test output
task test:local 2>&1 | tee test.log
```

### Common Log Locations

- **Docker logs:** `docker-compose logs -f <service>`
- **API logs:** `task logs:api`
- **Database logs:** `task logs:db`
- **Test output:** Captured by pytest
- **Migration logs:** Inline with `task db:migrate`

### Support Resources

- **Documentation:** `docs/guides/`
- **API Reference:** http://localhost:8000/docs
- **Task Reference:** `task --list`
- **Docker Status:** `docker-compose ps`
- **Health Check:** `task health:status`

---

## Related Documentation

- [Quickstart Guide](../quickstart/index.rst)
- [Docker Setup Guide](../quickstart/docker-checklist.md)
- [Developer Guide](../developer-guide.md)
- [API Reference](../api-quick-reference.md)
- [Migration Guide](../quickstart/migration.md)
