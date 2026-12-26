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

## 构建与部署

`game/build/web/` 下为 pygbag 生成的静态网页产物，可部署到任意静态托管服务（如 Cloudflare Pages）。
