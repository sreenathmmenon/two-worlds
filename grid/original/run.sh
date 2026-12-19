set -eu
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
for m in specialist three plain matched; do
 ../newsroom/.venv/bin/python -Bu run.py "$m"
 python3 -BS ../publishing/repo/grid/score_grid.py "$m"
done
