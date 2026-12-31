#!/bin/bash

VENV_DIR="venv-build"
RUFF="$VENV_DIR/bin/ruff"

# Check if the virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
	echo "Error: venv-build was not found."
	exit 1
fi

# Check if Ruff exists inside the virtual environment
if [ ! -x "$RUFF" ]; then
	echo "Error: Ruff is not installed in venv-build."
	exit 1
fi

# Format source files
echo "Formatting src/ with Ruff..."
"$RUFF" format --line-length 60 --config "indent-width=2" --config 'format.indent-style = "space"' src/

if [ $? -ne 0 ]; then
	echo "Error: Ruff formatting failed."
	exit 1
fi

echo "REMINDER: indent-width is set to 2."
echo "REMINDER: indent-style is set to space."
echo "Formatting completed successfully."
exit 0
