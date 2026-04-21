# Source Strategy

## First-batch target roles
1. 权威披露聚合源：作为完整性锚点
2. 交易所源：作为官方原始披露补充
3. 聚合页面/平台源：作为兜底和字段增强

## Adapter rules
- One source, one adapter module
- Adapter only fetches and maps to `RawNotice`
- No cross-source dedup logic inside adapters
- No business classification logic inside adapters

## Planned first placeholders
- `cninfo`
- `sse`
- `eastmoney`
