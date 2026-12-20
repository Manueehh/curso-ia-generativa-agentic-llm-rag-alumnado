#!/bin/bash
# Uso (en WSL): colibri.sh iniciar <modelo> | parar
export PATH=$PATH:/usr/local/cuda/bin
cd ~/colibri
mkdir -p ~/comparativa-colibri
case "$1" in
  iniciar)
    # Un solo modelo a la vez, con el mismo contexto que en Ollama
    echo $$ > ~/comparativa-colibri/pid
    exec python3 c/coli serve --model ~/colibri-models/$2 --ctx 16384 --gpu auto --auto-tier --no-think \
      --host 127.0.0.1 --port 8000 > ~/comparativa-colibri/servidor-$2.log 2>&1 ;;
  parar) [ -f ~/comparativa-colibri/pid ] && kill "$(cat ~/comparativa-colibri/pid)" ;;
esac
