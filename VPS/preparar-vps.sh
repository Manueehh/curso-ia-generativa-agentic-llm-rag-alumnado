#!/usr/bin/env bash
# Ejecutar como ubuntu tras copiar los cuatro archivos a ~/app.
set -euo pipefail
cd /home/ubuntu/app
test "$(id -un)" = ubuntu
uname -m
if [ "$(awk '/MemTotal/ {print $2}' /proc/meminfo)" -lt 1500000 ] &&
   [ "$(awk '/SwapTotal/ {print $2}' /proc/meminfo)" -eq 0 ]; then
    if sudo test -e /swapfile; then
        echo 'Revisa el archivo de intercambio existente antes de continuar.'
        exit 1
    fi
    sudo install -m 600 /dev/null /swapfile
    sudo fallocate -l 2G /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    grep -q '^/swapfile ' /etc/fstab ||
        echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi
free -h
python3 --version
sudo apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y python3-venv python3-pip iptables-persistent curl
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
sed 's/^Environment=AUTOR_PRACTICA=.*/Environment="AUTOR_PRACTICA=Carlos"/' curso-api.service |
    sudo tee /etc/systemd/system/curso-api.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable curso-api
sudo systemctl restart curso-api
curl -fsS --retry 8 --retry-connrefused --retry-delay 1 http://127.0.0.1:8000/salud
sudo iptables -C INPUT -p tcp --dport 8000 -m state --state NEW -j ACCEPT 2>/dev/null ||
    sudo iptables -I INPUT -p tcp --dport 8000 -m state --state NEW -j ACCEPT
sudo netfilter-persistent save
sudo iptables -L INPUT -n --line-numbers | head
systemctl status curso-api --no-pager
uname -m
