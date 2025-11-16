# Deployment Guide

**Learning Objectives:**
- Deploy TruthGraph to production
- Configure production environment
- Set up monitoring and logging
- Implement backup strategies
- Scale for high availability

## Prerequisites

- Completed [Getting Started](getting_started.md)
- Understanding of [Performance Tuning](performance.md)
- Docker and Docker Compose installed
- Production server or cloud instance

## Production Configuration

### Environment Variables

Create production `.env` file:

```bash
# .env.production

# ============================================================================
# Database Configuration (Production)
# ============================================================================
POSTGRES_DB=truthgraph_prod
POSTGRES_USER=truthgraph_prod
POSTGRES_PASSWORD=CHANGE_ME_TO_SECURE_PASSWORD_MIN_32_CHARS
POSTGRES_PORT=5432

# Database URL
DATABASE_URL=postgresql://truthgraph_prod:CHANGE_ME@postgres:5432/truthgraph_prod

# ============================================================================
# API Configuration (Production)
# ============================================================================
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=WARNING  # Reduce log verbosity

# CORS (if needed for web frontend)
CORS_ORIGINS=https://your-domain.com,https://www.your-domain.com

# ============================================================================
# Security
# ============================================================================
# API Authentication (future)
# API_KEY_ENABLED=true
# API_KEY=your-secure-api-key-here

# ============================================================================
# Performance
# ============================================================================
# Database connection pooling
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30

# Worker configuration
WORKER_PROCESSES=4
WORKER_THREADS=2

# ============================================================================
# Monitoring
# ============================================================================
ENABLE_METRICS=true
METRICS_PORT=9090

# Health check configuration
HEALTH_CHECK_INTERVAL=60
```

**Security Checklist:**
- [ ] Change default passwords
- [ ] Use strong passwords (32+ chars)
- [ ] Restrict CORS origins
- [ ] Enable HTTPS/TLS
- [ ] Configure firewall rules
- [ ] Set up API authentication (when available)

### Docker Compose Production

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: pgvector/pgvector:pg16
    container_name: truthgraph-postgres-prod
    restart: always
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - truthgraph-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: truthgraph-api-prod
    restart: always
    ports:
      - "${API_PORT}:8000"
      - "${METRICS_PORT:-9090}:9090"
    environment:
      DATABASE_URL: ${DATABASE_URL}
      LOG_LEVEL: ${LOG_LEVEL}
      WORKER_PROCESSES: ${WORKER_PROCESSES:-4}
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - model_cache:/app/models
      - logs:/app/logs
    networks:
      - truthgraph-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

volumes:
  postgres_data:
    driver: local
  model_cache:
    driver: local
  logs:
    driver: local

networks:
  truthgraph-network:
    driver: bridge
```

## Deployment Steps

### 1. Server Setup

**Ubuntu/Debian:**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt install docker-compose-plugin -y

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker compose version
```

### 2. Clone Repository

```bash
# Clone repository
git clone https://github.com/yourusername/truthgraph.git
cd truthgraph

# Checkout stable release
git checkout v1.0.0  # Use latest stable tag
```

### 3. Configure Environment

```bash
# Copy production environment template
cp .env.example .env.production

# Edit with secure values
nano .env.production

# Set secure database password
# Set API configuration
# Configure monitoring
```

### 4. Deploy Services

```bash
# Build images
docker compose -f docker-compose.prod.yml build

# Start services
docker compose -f docker-compose.prod.yml up -d

# Check status
docker compose -f docker-compose.prod.yml ps

# View logs
docker compose -f docker-compose.prod.yml logs -f
```

### 5. Initialize Database

```bash
# Run migrations
docker compose -f docker-compose.prod.yml exec api alembic upgrade head

# Load evidence corpus
docker compose -f docker-compose.prod.yml exec api \
  python scripts/embed_corpus.py data/samples/evidence_corpus.csv \
  --format csv --batch-size 64

# Verify database
docker compose -f docker-compose.prod.yml exec api \
  python -c "from truthgraph.db import SessionLocal; from truthgraph.schemas import Evidence; print(f'Evidence count: {SessionLocal().query(Evidence).count()}')"
```

### 6. Verify Deployment

```bash
# Health check
curl http://localhost:8000/health

# Test verification
curl -X POST http://localhost:8000/api/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"claim": "The Earth orbits the Sun"}'

# Check metrics
curl http://localhost:9090/metrics
```

## SSL/TLS Configuration

### Using Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/truthgraph

upstream truthgraph_api {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.truthgraph.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.truthgraph.com;

    # SSL certificates (use Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/api.truthgraph.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.truthgraph.com/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;

    # Proxy to TruthGraph API
    location / {
        proxy_pass http://truthgraph_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    limit_req zone=api_limit burst=20 nodelay;
}
```

**Enable site:**
```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/truthgraph /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

### Let's Encrypt SSL

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain certificate
sudo certbot --nginx -d api.truthgraph.com

# Auto-renewal (already configured)
sudo certbot renew --dry-run
```

## Monitoring Setup

### Prometheus Configuration

Create `prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'truthgraph'
    static_configs:
      - targets: ['truthgraph-api-prod:9090']
    metrics_path: '/metrics'
```

### Grafana Dashboard

Add to `docker-compose.prod.yml`:

```yaml
  prometheus:
    image: prom/prometheus:latest
    container_name: truthgraph-prometheus
    restart: always
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9091:9090"
    networks:
      - truthgraph-network

  grafana:
    image: grafana/grafana:latest
    container_name: truthgraph-grafana
    restart: always
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
    networks:
      - truthgraph-network
```

## Backup Strategies

### Database Backups

**Automated daily backups:**

```bash
#!/bin/bash
# backup.sh - Daily database backup script

BACKUP_DIR="/var/backups/truthgraph"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/truthgraph_$DATE.sql.gz"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
docker compose -f docker-compose.prod.yml exec -T postgres \
  pg_dump -U truthgraph_prod truthgraph_prod | gzip > $BACKUP_FILE

# Keep only last 7 days
find $BACKUP_DIR -name "truthgraph_*.sql.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_FILE"
```

**Cron job:**
```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /path/to/backup.sh >> /var/log/truthgraph-backup.log 2>&1
```

### Restore from Backup

```bash
# Stop API service
docker compose -f docker-compose.prod.yml stop api

# Restore database
gunzip < /var/backups/truthgraph/truthgraph_20250115_020000.sql.gz | \
  docker compose -f docker-compose.prod.yml exec -T postgres \
  psql -U truthgraph_prod truthgraph_prod

# Start API service
docker compose -f docker-compose.prod.yml start api
```

## Logging

### Centralized Logging

Configure log aggregation:

```yaml
# docker-compose.prod.yml - Add logging section

services:
  api:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### Log Rotation

```bash
# /etc/logrotate.d/truthgraph

/var/lib/docker/containers/*/*.log {
  daily
  rotate 7
  compress
  delaycompress
  missingok
  notifempty
}
```

## Scaling

### Horizontal Scaling

Deploy multiple API instances:

```yaml
# docker-compose.prod.yml

services:
  api:
    deploy:
      replicas: 3  # Run 3 instances
      resources:
        limits:
          cpus: '2'
          memory: 4G

  nginx:
    image: nginx:latest
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    ports:
      - "80:80"
      - "443:443"
```

**Load balancer config:**
```nginx
# nginx.conf

upstream truthgraph_backend {
    least_conn;
    server truthgraph-api-1:8000;
    server truthgraph-api-2:8000;
    server truthgraph-api-3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://truthgraph_backend;
    }
}
```

## Maintenance

### Update Deployment

```bash
# Pull latest changes
git pull origin main

# Rebuild images
docker compose -f docker-compose.prod.yml build

# Rolling update
docker compose -f docker-compose.prod.yml up -d --no-deps --build api

# Run migrations if needed
docker compose -f docker-compose.prod.yml exec api alembic upgrade head
```

### Health Monitoring

Create monitoring script:

```bash
#!/bin/bash
# monitor.sh - Health check script

STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)

if [ $STATUS -ne 200 ]; then
    echo "Health check failed: HTTP $STATUS"
    # Send alert (email, Slack, etc.)
    exit 1
fi

echo "Health check OK"
```

## Troubleshooting Production

### Common Issues

**Service won't start:**
```bash
# Check logs
docker compose -f docker-compose.prod.yml logs api

# Check disk space
df -h

# Check memory
free -h
```

**High memory usage:**
```bash
# Restart services
docker compose -f docker-compose.prod.yml restart api

# Check resource limits
docker stats
```

**Database connection errors:**
```bash
# Check database status
docker compose -f docker-compose.prod.yml exec postgres pg_isready

# Check connections
docker compose -f docker-compose.prod.yml exec postgres \
  psql -U truthgraph_prod -c "SELECT count(*) FROM pg_stat_activity;"
```

## Summary

You've learned:
- Production environment configuration
- Deployment steps and best practices
- SSL/TLS setup with Nginx
- Monitoring with Prometheus and Grafana
- Backup and restore strategies
- Scaling and maintenance procedures

Your TruthGraph deployment is now ready for production use!

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [PostgreSQL Best Practices](https://www.postgresql.org/docs/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
