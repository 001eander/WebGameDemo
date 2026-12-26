# WebGameDemo

使用 Python + [pygame](https://www.pygame.org/) 编写、通过 [pygbag](https://pygame-web.github.io/) 打包为 WebAssembly 的网页小游戏 Demo。

## 环境要求

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## 本地运行

```bash
uv sync
uv run pygbag game
```

然后在浏览器中打开 <http://localhost:8000>。

## 代码检查（lint / format）

项目使用 [pre-commit](https://pre-commit.com/) 管理 [Ruff](https://docs.astral.sh/ruff/) 的 lint 与格式化（Ruff 配置见 `pyproject.toml`，hook 配置见 `.pre-commit-config.yaml`）。

首次克隆仓库后安装 git hook：

```bash
uv sync
uv run pre-commit install
```

之后每次 `git commit` 会自动运行 `ruff-check --fix` 和 `ruff-format`；如果 hook 修改了文件，重新 `git add` 后再提交。

手动检查全部文件：

```bash
uv run pre-commit run --all-files
```

## 构建与部署

构建产物位于 `game/build/web/`，由 GitHub Actions 自动部署到 Cloudflare Pages 项目 `web-game-demo`（<https://web-game-demo-2ea.pages.dev>）。

- **CI**（`.github/workflows/ci.yml`）：所有 PR 和 push 到 `main` 时运行 pre-commit 检查。
- **CD**：push 到 `main` 且 `lint` 通过后，自动执行 `uv run pygbag --build game`，并通过 `wrangler pages deploy` 发布。

本地构建：

```bash
uv run pygbag --build game
```
