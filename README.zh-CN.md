# 微信开源溯源工具（WeChat Open Source Finder）

[![CI](https://github.com/CnHugo76/wechat-open-source-finder/actions/workflows/ci.yml/badge.svg)](https://github.com/CnHugo76/wechat-open-source-finder/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

[English](README.md) | 简体中文

WeChat Open Source Finder 是一个早期阶段的 Python 网页工具，用于寻找微信文章背后
可能的公开网页来源。

许多中文技术内容会被转载或改写成微信文章，而原始的公开博客、文档页面或项目笔记往往
难以追溯。本工具接收一个微信文章的 URL、标题或正文文本，提取高区分度的检索短语，
搜索公开网络，按域名对候选结果聚类，并给出最可能的来源页面。

## 功能特性

- 接收微信文章的 URL、标题、正文文本以及可选的公众号名称。
- 当提供 URL 时，自动抓取页面可读文本。
- 从文章中提取**中文与英文**的高区分度短语，构建多条检索查询。
  - 中文：引号短语（`「」『』""''《》【】`）、区分度高的句子、可选的 jieba 分词关键词。
  - 英文：产品/项目名、带缩写的专有名词短语。
- 通过**可插拔的搜索源**检索公开网络：默认使用免 API Key 的 DuckDuckGo HTML，
  也可切换到官方 SerpAPI。
- 按域名对候选页面聚类，并依据可解释的证据进行打分排序。
- 提供一个小型 FastAPI 网页界面用于人工排查，以及一个返回结构化结果的 JSON API。
- 内置离线评测/基准 harness，用确定性的录制用例跟踪溯源质量。
- 覆盖查询构建、搜索解析、排序、网页读取、缓存与应用层的单元/集成测试。

## 适用场景

- 为转载的微信技术文章追溯可能的原始来源。
- 帮助研究者与学生核对原始素材。
- 查找与某篇微信文章相关的公开博客或项目笔记。
- 为中文网络生态下的溯源实验搭建一个小而可审计的基线。

## 当前状态

这是一个 MVP。它适合用于人工溯源，但不应被当作权威的抄袭检测或归属判定系统。
检索结果取决于公开网络的索引情况、文章措辞，以及原始来源是否仍可访问。

## 快速开始

使用 [uv](https://docs.astral.sh/uv/) 安装依赖：

```bash
uv sync --extra dev
```

运行本地网页应用：

```bash
uv run uvicorn wechat_open_source_finder.app.main:create_app --factory --reload
```

然后打开：

```text
http://127.0.0.1:8000
```

## JSON API

除了网页表单，也可以编程方式调用：

```bash
curl -X POST http://127.0.0.1:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"title": "文章标题", "content": "正文文本……"}'
```

返回结构化的 JSON，包含判定结果、域名聚类、命中页面与使用的查询。

## 搜索源配置

| 方式 | 示例 |
| --- | --- |
| 环境变量 | `WOSF_SEARCH_PROVIDER=serpapi` |
| 代码中指定 | `SearchService(provider="serpapi")` |

使用 SerpAPI 时需设置 `WOSF_SERPAPI_KEY`。详见 [docs/providers.md](docs/providers.md)。

## 评测

```bash
uv run python -m wechat_open_source_finder.evaluation.runner
```

输出 top-1 域名命中率、recall@5 与判定准确率，并写出 JSON 报告。
详见 [docs/evaluation.md](docs/evaluation.md)。

## 测试与检查

```bash
uv run pytest                  # 测试
uv run ruff check src tests    # 代码风格
uv run mypy src                # 类型检查
```

## 工作原理

1. `input_resolver` 规整标题、正文、URL 与公众号名称；提供 URL 时由 `web_reader`
   抓取可读文本。
2. `query_builder` 借助 `phrase_extraction` 提取中英文区分度短语，构建检索查询。
3. 搜索源（默认 `duckduckgo_html`，可选 `serpapi`）执行检索并解析结果。
4. `domain_ranker` 按域名聚类并为候选来源页打分。
5. FastAPI 应用渲染表单与排序后的证据，JSON API 返回同样的结果。

## 目录结构

```text
src/wechat_open_source_finder/
  app/                    FastAPI 应用、模板与静态资源
  core/                   输入解析、短语提取、查询构建、排序、缓存、HTTP
  core/search/            可插拔搜索源（base / registry / duckduckgo / serpapi）
  evaluation/             离线评测 harness 与种子用例
tests/
  unit/                   核心行为单元测试
  integration/            应用级集成测试
  fixtures/               用于确定性测试的 HTML/JSON 固定数据
```

## 参与贡献

欢迎贡献。当前最有价值的贡献是：能复现错误或弱候选的真实用例、溯源失败的测试固定数据、
对短语提取与排序的改进，以及文档完善。提交 PR 前请阅读
[CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

本项目基于 MIT 许可证开源，详见 [LICENSE](LICENSE)。
