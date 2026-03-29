#!/usr/bin/env bash

# Change to the directory of this script so it runs correctly when double-clicked
cd "$(dirname "$0")"

# Create a symlink named "Soundwave" pointing to the python binary in the venv.
# This forces macOS to read the process name as "Soundwave" instead of "python3.14"
# for the Dock and the Menu Bar.
pushd venv/bin > /dev/null
ln -sf python Soundwave
popd > /dev/null

# Execute the application using the renamed symlink
./venv/bin/Soundwave main.py
