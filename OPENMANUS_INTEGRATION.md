# OpenManus Integration for JesterGPT

This document provides detailed instructions for integrating OpenManus with the JesterGPT system, along with fallback options if installation proves difficult.

## What is OpenManus?

OpenManus is a specialized legal AI agent that provides enhanced capabilities for legal analysis and research. It's designed to work alongside other AI models to provide more accurate and context-aware legal insights.

## Installation Options

### Option A: Standard Installation (If Available)

If OpenManus is available through standard channels:

```bash
# Install from PyPI (if available)
pip install openmanus

# Or with specific version
pip install openmanus==1.0.0
```

### Option B: Installation from Private Repository

If OpenManus is hosted in a private repository:

```bash
# Install using private repo URL with authentication
pip install git+https://username:password@github.com/organization/openmanus.git

# Or with SSH
pip install git+ssh://git@github.com/organization/openmanus.git
```

### Option C: Local Installation from Source

If you have the source code available:

```bash
# Clone the repository
git clone https://github.com/organization/openmanus.git

# Navigate to the directory
cd openmanus

# Install in development mode
pip install -e .
```

## Fallback Options

JesterGPT implements a fallback system for OpenManus integration. If the main OpenManus package cannot be installed, the system will try the following alternatives in order (configurable in `openmanus_config.json`):

1. **OpenManus API**: Uses the OpenManus API instead of the local package
2. **Mock OpenManus**: Uses a simplified mock implementation for development/testing
3. **Enhanced Local Processor**: Uses a local knowledge base for basic legal analysis

## Configuration

The OpenManus integration can be configured using the `openmanus_config.json` file:

```json
{
  "use_openmanus": true,
  "fallback_preference": ["api", "mock", "enhanced_local"],
  "api_settings": {
    "base_url": "https://api.openmanus.com",
    "timeout_seconds": 30,
    "max_retries": 3
  },
  "mock_settings": {
    "response_style": "detailed",
    "include_citations": true
  },
  "enhanced_local_settings": {
    "knowledge_base_path": "legal_knowledge_base.json"
  }
}
```

## Testing the Integration

You can test the OpenManus integration using the provided test script:

```bash
python test_openmanus.py
```

This script will try all possible OpenManus implementations and report which one works.

## Troubleshooting

### Package Not Found

If you receive "No matching distribution found for openmanus":

```bash
# Try specifying the repository
pip install --index-url https://special-repo.com/simple/ openmanus

# Or try installing with extra dependencies
pip install "openmanus[all]"
```

### Dependency Conflicts

If you encounter dependency conflicts:

```bash
# Create a fresh virtual environment
python -m venv openmanus-env
source openmanus-env/bin/activate  # On Windows: openmanus-env\Scripts\activate

# Install with isolated dependencies
pip install --isolated openmanus
```

### Permission Issues

If you face permission issues:

```bash
# Install for the current user only
pip install --user openmanus

# Or use sudo (not recommended but sometimes necessary)
sudo pip install openmanus
```

## Best Practices

1. Always initialize OpenManus in a try-except block with a fallback option
2. Cache responses from OpenManus to reduce API calls
3. Implement graceful degradation when OpenManus is unavailable
4. Log all interactions with OpenManus for debugging
5. Consider running OpenManus in a separate process to isolate potential issues 