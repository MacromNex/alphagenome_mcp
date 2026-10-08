#!/bin/bash
# Quick setup script for AlphaGenome MCP
# Production-ready MCP server for Google DeepMind's AlphaGenome API

set -e
cd "$(dirname "$0")"

# Keep this in sync with the Manual Installation block in README.md.
PY_VERSION=3.11
DEPS="fastmcp loguru click pandas numpy tqdm alphagenome"

echo "Setting up AlphaGenome MCP (Python ${PY_VERSION})..."

# Create conda/mamba environment
(command -v mamba >/dev/null 2>&1 && mamba create -p ./env "python=${PY_VERSION}" pip -y) || \
(command -v conda >/dev/null 2>&1 && conda create -p ./env "python=${PY_VERSION}" pip -y) || \
(echo "Warning: Neither mamba nor conda found, creating venv instead" && python3 -m venv ./env)

# Install the full dependency set (not just fastmcp)
# shellcheck disable=SC2086
./env/bin/pip install ${DEPS}

echo "Setup complete for AlphaGenome MCP!"
echo "To activate: conda activate ./env"
echo "Run the server with: mamba run -p ./env python src/server.py"
