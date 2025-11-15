# TruthGraph Documentation Setup

This directory contains the Sphinx documentation for TruthGraph, automatically generated from Google-style docstrings in the source code.

## Quick Start

### Install Documentation Dependencies

```bash
# Using task (recommended)
task docs:install

# Or with uv directly
uv sync --extra docs
```

### Build Documentation

```bash
# Build HTML documentation
task docs:build

# Clean and rebuild
task docs:rebuild

# Open in browser
task docs:open
```

### Check Documentation Coverage

```bash
# Check which modules need docstrings
task docs:coverage
```

## Available Tasks

All documentation tasks are in `Taskfile.yml`:

| Task | Description |
|------|-------------|
| `task docs:install` | Install Sphinx and extensions |
| `task docs:build` | Build HTML documentation |
| `task docs:clean` | Clean generated files |
| `task docs:rebuild` | Clean and rebuild |
| `task docs:coverage` | Check docstring coverage |
| `task docs:serve` | Serve docs at http://localhost:8080 |
| `task docs:open` | Open docs in browser |
| `task docs:watch` | Auto-rebuild on changes (requires sphinx-autobuild) |

## Documentation Structure

```
docs/
├── conf.py                    # Sphinx configuration
├── index.rst                  # Main documentation index
├── api/                       # API reference (auto-generated)
│   ├── index.rst
│   ├── ml/                    # ML services
│   ├── services/              # Core services
│   ├── api_routes.rst         # REST API routes
│   ├── models.rst             # Pydantic models
│   └── validation.rst         # Validation utilities
├── guides/                    # User guides
│   ├── index.rst
│   └── quickstart/            # Quick start guides
└── _build/                    # Generated HTML (gitignored)
    └── html/
        └── index.html         # Start here!
```

## Docstring Format

All Python code uses **Google-style docstrings**:

```python
def example_function(arg1: str, arg2: int) -> str:
    """One-line summary ending with period.

    Optional longer description explaining purpose and behavior.

    Args:
        arg1: Description of arg1.
        arg2: Description of arg2.

    Returns:
        Description of return value.

    Raises:
        ValueError: When this exception is raised.

    Example:
        >>> result = example_function("test", 42)
        >>> print(result)
        expected_output

    Note:
        Important notes about thread-safety, performance, etc.
    """
    return f"{arg1}_{arg2}"
```

## Building with ML Dependencies

To build documentation for ML services (which require torch), install ML extras:

```bash
uv sync --extra docs --extra ml
task docs:rebuild
```

## Viewing the Documentation

After building:

1. **Open in browser:**
   ```bash
   task docs:open
   ```

2. **Or serve locally:**
   ```bash
   task docs:serve
   # Visit http://localhost:8080
   ```

3. **Or open directly:**
   - Open `docs/_build/html/index.html` in your browser

## Configuration

Sphinx configuration is in [`conf.py`](./conf.py):

- **Theme:** sphinx_rtd_theme (Read the Docs)
- **Extensions:**
  - `sphinx.ext.autodoc` - Auto-generate docs from docstrings
  - `sphinx.ext.napoleon` - Google/NumPy docstring support
  - `sphinx_autodoc_typehints` - Type hint rendering
  - `myst_parser` - Markdown support
  - `sphinx.ext.viewcode` - Source code links
  - `sphinx.ext.intersphinx` - Cross-project links

## Adding New Modules

To document a new Python module:

1. **Add docstrings** to your code (Google format)

2. **Create/update .rst file** in `docs/api/`:
   ```rst
   My New Module
   =============

   .. automodule:: truthgraph.my.new.module
      :members:
      :undoc-members:
      :show-inheritance:
   ```

3. **Rebuild documentation:**
   ```bash
   task docs:rebuild
   ```

## Troubleshooting

### Import Errors

If you see `ModuleNotFoundError` for ML dependencies:
```bash
uv sync --extra docs --extra ml
```

### Missing Modules

If autodoc can't find a module, ensure:
1. Module has `__init__.py`
2. Module path is correct in .rst file
3. Module doesn't have import errors

### Warnings

Warnings are okay! The build completes successfully with warnings about:
- Missing static files (auto-created)
- Missing ML dependencies (unless you need them)
- Duplicate object descriptions (from multiple imports)

## Documentation Coverage

Check which modules need docstrings:

```bash
task docs:coverage
```

This generates a report in `docs/_build/coverage/python.txt` showing:
- ✓ Documented functions/classes
- ✗ Missing docstrings

## Contributing

When adding new features:

1. **Write docstrings** for all public APIs
2. **Include examples** in docstrings where helpful
3. **Run coverage check** to ensure nothing is missed:
   ```bash
   task docs:coverage
   ```
4. **Rebuild docs** to verify:
   ```bash
   task docs:rebuild && task docs:open
   ```

## References

- [Sphinx Documentation](https://www.sphinx-doc.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- [Napoleon Extension](https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html)
