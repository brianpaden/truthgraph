Troubleshooting
===============

This section contains troubleshooting guides for common issues encountered during development and deployment.

.. toctree::
   :maxdepth: 2
   :caption: Troubleshooting Guides

   dev_environment

Developer Environment
---------------------

The :doc:`dev_environment` guide covers common issues with:

- Python and uv setup
- Task runner configuration
- Docker development environment
- Database migrations and pgvector
- ML model caching and GPU support
- Testing infrastructure
- Platform-specific issues (Windows/Linux/macOS)

Quick Diagnostics
-----------------

If you're experiencing issues, start with these commands:

.. code-block:: bash

   # Check all dependencies
   python --version    # Should be 3.12+
   uv --version        # Latest uv
   task --version      # Latest go-task
   docker --version    # Docker 20+

   # Check services
   docker-compose ps
   task health:check
   curl http://localhost:8000/health

   # View logs
   task logs

Common Issues
-------------

Environment Setup
~~~~~~~~~~~~~~~~~

- **Python version mismatch**: Install Python 3.12+
- **uv not found**: Install via ``curl -LsSf https://astral.sh/uv/install.sh | sh``
- **Missing dependencies**: Run ``task install``

Docker Issues
~~~~~~~~~~~~~

- **Containers not starting**: Check ``task logs``
- **Port conflicts**: Change ports in ``.env``
- **Volume issues**: Run ``task reset``

Database Issues
~~~~~~~~~~~~~~~

- **Migration failures**: Run ``task db:migrate``
- **Connection errors**: Verify ``docker-compose ps postgres``
- **Missing pgvector**: Ensure using ``pgvector/pgvector:pg16`` image

ML Model Issues
~~~~~~~~~~~~~~~

- **Slow first startup**: Models downloading (~520MB)
- **Models re-download**: Check volume mounts in ``docker-compose.yml``
- **GPU not detected**: Run ``task gpu:check``

Getting Help
------------

When reporting issues, collect diagnostic information:

.. code-block:: bash

   # System diagnostics
   uv --version > debug.log
   python --version >> debug.log
   docker --version >> debug.log

   # Service logs
   docker-compose logs --tail=100 > docker.log

   # Database status
   task db:migrate:status > db.log

Support Resources
-----------------

- Developer Guide: :doc:`../developer-guide`
- Quickstart: :doc:`../quickstart/index`
- API Reference: :doc:`../api-quick-reference`
- Task Reference: Run ``task --list``
