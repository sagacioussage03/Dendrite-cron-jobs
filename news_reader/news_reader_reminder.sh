#!/bin/bash

# Navigate to the directory where the script is located to avoid cron path issues
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv_news_reader"
PYTHON_SCRIPT="$SCRIPT_DIR/news_reader.py"

# Check if the current active virtual environment matches our target
if [[ "$VIRTUAL_ENV" != "$VENV_DIR" ]]; then
    echo "Activating virtual environment: $VENV_DIR"

    # Check if the activation script exists before trying to source it
    if [ -f "$VENV_DIR/bin/activate" ]; then
        source "$VENV_DIR/bin/activate"
    else
        echo "Error: Virtual environment not found at $VENV_DIR"
        exit 1
    fi
else
    echo "Virtual environment already active."
fi

# Run the python script
echo "Starting the news reader..."
python "$PYTHON_SCRIPT"