# Contributing to SystemGlance

Thank you for your interest in contributing to SystemGlance! This guide will help you get started.

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- A terminal emulator with color support

### Development Setup

1. **Fork and clone the repository**

```bash
git clone https://github.com/yourusername/systemglance.git
cd systemglance
```

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install development dependencies**

```bash
pip install -e ".[dev]"
```

4. **Run the tests**

```bash
pytest
```

5. **Run the linter**

```bash
ruff check src/
```

## Development Workflow

### Branch Naming

Use descriptive branch names:

- `feature/add-gpu-monitoring` - New features
- `fix/memory-calculation-error` - Bug fixes
- `docs/update-api-reference` - Documentation
- `refactor/simplify-metrics-collection` - Code improvements

### Code Style

We follow PEP 8 with some modifications:

- Line length: 100 characters
- Use double quotes for strings
- Use type hints for all public functions

```python
# Good
def calculate_percentage(used: int, total: int) -> float:
    """Calculate usage percentage.
    
    Args:
        used: Amount used in bytes
        total: Total amount in bytes
    
    Returns:
        Usage percentage as float (0-100)
    """
    if total == 0:
        return 0.0
    return (used / total) * 100

# Bad
def calc_pct(u, t):
    return u/t*100 if t else 0
```

### Commit Messages

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code changes that neither fix bugs nor add features
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**

```
feat(metrics): add GPU monitoring support

fix(dashboard): correct memory calculation overflow

docs(api): add examples for custom components
```

## Adding New Features

### Adding a New Component

1. Create a new file in `src/systemglance/components/`

```python
# src/systemglance/components/my_component.py
from .base import BaseComponent

class MyComponent(BaseComponent):
    """Description of your component."""
    
    def __init__(self, config):
        super().__init__(config)
        self.title = "My Component"
    
    def update(self, metrics: dict) -> None:
        """Update component with new metrics."""
        pass
    
    def render(self, width: int, height: int) -> list[str]:
        """Render the component."""
        return []
```

2. Export it in `src/systemglance/components/__init__.py`

3. Add tests in `tests/test_components.py`

4. Update documentation

### Adding a New Metric

1. Add the collection function in `src/systemglance/metrics.py`

```python
def get_my_metric() -> dict:
    """Collect my custom metric.
    
    Returns:
        Dictionary with metric data
    """
    # Implementation
    return {}
```

2. Add tests in `tests/test_metrics.py`

3. Update the API documentation

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=systemglance

# Run specific test file
pytest tests/test_metrics.py

# Run specific test
pytest tests/test_metrics.py::test_get_cpu_percent
```

### Writing Tests

```python
import pytest
from systemglance.metrics import get_cpu_percent

def test_get_cpu_percent_returns_float():
    """CPU percent should return a float."""
    result = get_cpu_percent()
    assert isinstance(result, float)

def test_get_cpu_percent_in_range():
    """CPU percent should be between 0 and 100."""
    result = get_cpu_percent()
    assert 0 <= result <= 100

@pytest.fixture
def mock_config():
    """Provide a mock configuration for tests."""
    return Config(refresh_interval=1.0, theme="default")
```

## Documentation

### Docstrings

Use Google-style docstrings:

```python
def format_bytes(bytes_value: int, precision: int = 2) -> str:
    """Format bytes as human-readable string.
    
    Args:
        bytes_value: Number of bytes to format
        precision: Decimal places to include
    
    Returns:
        Formatted string like "1.50 GB"
    
    Raises:
        ValueError: If bytes_value is negative
    
    Examples:
        >>> format_bytes(1536)
        '1.50 KB'
        >>> format_bytes(1073741824)
        '1.00 GB'
    """
```

### Updating Documentation

When adding features, update:

1. `docs/API.md` - API reference
2. `docs/USAGE.md` - Usage examples
3. `docs/CONFIGURATION.md` - If new config options
4. `README.md` - If significant feature
5. `CHANGELOG.md` - Add entry under "Unreleased"

## Pull Request Process

1. **Create your branch** from `main`

2. **Make your changes** following the guidelines above

3. **Test your changes**
   ```bash
   pytest
   ruff check src/
   ```

4. **Update documentation** as needed

5. **Commit your changes** with clear commit messages

6. **Push to your fork** and create a Pull Request

7. **Fill out the PR template** with:
   - Description of changes
   - Related issues
   - Screenshots (if UI changes)
   - Testing performed

8. **Wait for review** - maintainers will review your PR

### PR Checklist

- [ ] Code follows project style guidelines
- [ ] Tests pass locally
- [ ] New code has tests
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Commit messages follow convention

## Getting Help

- **Questions?** Open a [Discussion](https://github.com/systemglance/systemglance/discussions)
- **Found a bug?** Open an [Issue](https://github.com/systemglance/systemglance/issues)
- **Security issue?** Email security@systemglance.dev

## Code of Conduct

Please be respectful and constructive in all interactions. We're all here to build something useful together.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
