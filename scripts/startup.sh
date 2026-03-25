#!/bin/bash

if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "Virtual environment not active. Activating..."
    source venv/Scripts/activate   # Windows-style venv inside Git Bash
else
    echo "Virtual environment already active: $VIRTUAL_ENV"
fi

if ! pip show transcript-analyzer >/dev/null 2>&1; then
    echo "Installing transcript-analyzer in editable mode..."
    pip install -e .
else
    echo "Package is already installed."
fi


search