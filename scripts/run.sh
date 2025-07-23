#!/bin/bash -e
. $HOME/miniconda3/etc/profile.d/conda.sh
conda activate rowing-app
cd /home/cjc233/rowing-app/
SCRIPT_NAME=/rowing-app exec gunicorn -w 4 -b unix:/home/cjc233/rowing-app/web.sock --timeout 300 --log-level debug --log-file - --access-logfile - --error-logfile - 'frontend.app:create_app()'
