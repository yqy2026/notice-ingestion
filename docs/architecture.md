# Architecture Notes

## Current scope
- Focus on notice ingestion as an event-input layer
- Keep source adapters replaceable
- Separate raw ingestion, normalization, and event extraction

## First-phase design decisions
1. 独立仓库，不和 wiki 仓库混放。
2. 先定义统一 schema，再逐步接入具体源。
3. 先做标题级事件初筛，再扩到正文/PDF 深解析。
4. source adapter 必须可替换，避免对单一开源仓库形成硬依赖。

## Planned next steps
- Add concrete source adapters
- Add scheduler and incremental state persistence
- Add dedup policy beyond source-local IDs
- Add downstream exporters for wiki / alerts
