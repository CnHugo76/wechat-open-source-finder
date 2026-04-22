# WeChat Open Source Finder

一个刻意做简单的 MVP 工具：

- 输入微信文章正文、标题或 URL
- 从文本里提取高辨识度短语
- 用搜索引擎直接搜索
- 按域名聚合候选结果
- 输出高疑似公开博客来源

## Run

```bash
uv sync --extra dev
uv run uvicorn wechat_open_source_finder.app.main:create_app --factory --reload
```

打开 <http://127.0.0.1:8000>

## Test

```bash
uv run pytest
uv run ruff check src tests
```

