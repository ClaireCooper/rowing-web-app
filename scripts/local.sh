#!/bin/bash -e

REMOTE_SERVER=cjc233@shell.srcf.net
WEB_SERVER=cjc233@webserver.srcf.net
KEY_FILE="${KEY_FILE:-$HOME/.ssh/srcf}"

find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
find . -name '*.pyc' -delete 2>/dev/null || true
ssh $REMOTE_SERVER -i $KEY_FILE mkdir -p rowing-app/ public_html/rowing-app/
scp -ri $KEY_FILE frontend backend requirements.txt utils/rowing-app.service scripts/{run,server}.sh $REMOTE_SERVER:rowing-app/
scp -i $KEY_FILE utils/.htaccess $REMOTE_SERVER:public_html/rowing-app/
ssh $WEB_SERVER -i $KEY_FILE ./rowing-app/server.sh
