# Daily Investment Report

这是一个面向你当前需求的 MVP：每天自动生成“比特币 + 黄金 + 国产芯片”的投资日报，并在一个网页里查看。

## 这版升级了什么
- 不再依赖 yfinance，改为更贴近你截图建议的数据源组合：
  - 比特币：CoinGecko（并在报告中标注可对照 Binance）
  - 黄金：metals.live 现货接口（并在报告中标注 LBMA/ICE/上金所）
  - 国产芯片：东方财富接口（ETF `159995`）
- 日报结构按你给的 5 区块输出：
  1. 今日总览
  2. 价格卡片（当前价、日涨跌、7日、30日）
  3. 驱动因素
  4. 今日事件
  5. AI摘要模板
- 新增生产部署支持：`gunicorn + Procfile`，可直接部署到 Render。

## 在本地直接运行（不依赖 Codex 端口预览）
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python report_generator.py
python app.py
```
然后在你自己的电脑浏览器打开：`http://127.0.0.1:5000`。

## Codex Cloud 说明（重要）
如果你当前 Codex 页面没有 `Ports / Port Forward / Preview / Open in Browser` 入口，通常意味着当前会话**不能直接暴露 Web 端口给外部浏览器**。这种情况下你只能：
1. 在终端里生成日报文件并查看 `reports/*.md`；或
2. 把项目部署到外部平台（如 Render）后访问公网地址。

## 优先方案：部署到 Render（推荐）
### 1) 准备仓库
确保仓库中已有：
- `requirements.txt`（含 `flask` 与 `gunicorn`）
- `Procfile`：`web: gunicorn app:app --bind 0.0.0.0:$PORT`

### 2) 在 Render 创建服务
1. 登录 Render，点击 **New +** -> **Web Service**。
2. 选择你的 GitHub 仓库。
3. 配置：
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
4. 点击创建并等待部署完成。

### 3) 首次部署后生成日报
Render Shell（或本地）执行：
```bash
python report_generator.py
```
生成 `reports/report-YYYY-MM-DD.md` 后刷新 Render 站点即可看到内容。

> 说明：当前版本把日报写在本地磁盘，Render 重启/重部署后文件可能丢失。若要长期保留历史，建议下一步接入数据库或对象存储。

## 其他平台部署速览
- **Vercel**：更适合前端/Serverless，不是 Flask 长驻进程首选；可改造为 Serverless Python 后部署。
- **Railway**：与 Render 类似，安装依赖后用 `gunicorn app:app --bind 0.0.0.0:$PORT` 启动。
- **Hugging Face Spaces**：可用 Docker/Gradio/Streamlit；Flask 需按其容器规范包装。

## 一键启动（开发环境）
```bash
./run.sh
```
脚本会自动：创建虚拟环境、安装依赖、生成当日日报并启动网页服务。

## 说明
- 部分数据源免费接口有频率限制或字段变化，若失败会在日报中显示 N/A 或错误提示。
- 本工具用于信息聚合，不构成投资建议。
