#!/bin/bash -e

. $HOME/miniconda3/etc/profile.d/conda.sh
cd $HOME/rowing-app/
conda activate rowing-app
pip install -r requirements.txt
mkdir -p $HOME/.config/systemd/user/
cp rowing-app.service  $HOME/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable rowing-app
systemctl --user restart rowing-app
