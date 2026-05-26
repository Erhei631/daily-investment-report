#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python report_generator.py

if ! python -c "import flask" >/dev/null 2>&1; then
  echo "检测到未安装 Flask，尝试安装依赖..."
  if ! python -m pip install -r requirements.txt; then
    cat <<'MSG'
依赖安装失败（当前环境网络受限）。
你仍可查看已生成的日报文件：reports/report-YYYY-MM-DD.md
若要启动网页，请在可联网环境执行：
  python -m pip install -r requirements.txt
MSG
    exit 1
  fi
fi

cat <<'MSG'
服务即将启动在 0.0.0.0:5000
如果你在本机终端运行本项目，浏览器打开：
  http://127.0.0.1:5000
如果你在云端/容器运行本项目，请使用“端口转发/Port Forward”后的访问链接，
不要在你自己的电脑上直接打开 127.0.0.1:5000。
MSG

exec python app.py
