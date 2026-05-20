#!/bin/bash
cd "$(dirname "$0")"

SCALE="${GRANGE_SCALE:-2}"

if [[ " $* " == *" --headless "* ]]; then
    echo "Running headless simulation mode..."
    PYTHONPATH=. ./venv/bin/python3 src/main.py "$@"
else
    PYTHONPATH=. ./venv/bin/python3 src/main.py --scale "$SCALE" "$@"
    EXIT_CODE=$?
    if [ $EXIT_CODE -ne 0 ]; then
        echo ""
        echo "Graphical mode failed (exit code $EXIT_CODE)."
        echo "This is usually because no display is available."
        echo "Try: ./run.sh --headless --ticks 500"
        echo "Or set scale: GRANGE_SCALE=3 ./run.sh"
        exit $EXIT_CODE
    fi
fi