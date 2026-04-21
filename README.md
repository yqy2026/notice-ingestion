# notice-ingestion

A-share公告采集与事件化输入的独立基础设施仓库。

## 当前目标
- 建立可扩展的公告采集骨架
- 统一 raw_notice / normalized_notice / event_candidate 三层模型
- 为后续多源 adapter、调度、去重、补抓、监控打基础

## 第一阶段范围
- 定义仓库结构
- 定义核心数据模型
- 定义 adapter 接口
- 预留 scheduler / dedup / downstream 输出模块

## 非目标
- 暂不实现全市场生产级采集
- 暂不接入具体第三方源
- 暂不实现完整 PDF 解析和分类模型

## 目录
- `src/notice_ingestion/models/`：统一数据模型
- `src/notice_ingestion/adapters/`：数据源适配器接口与实现
- `src/notice_ingestion/pipeline/`：标准化、去重、分类等流水线
- `src/notice_ingestion/storage/`：状态、存储抽象
- `src/notice_ingestion/config/`：配置模型
- `tests/`：测试
- `docs/`：设计文档
- `samples/`：样例输入输出
