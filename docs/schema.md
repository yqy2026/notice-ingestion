# Schema

## raw_notice
Source-native notice payload after fetch.

Core fields:
- `source_name`
- `source_notice_id`
- `security_code`
- `security_name`
- `title`
- `published_at`
- `detail_url`
- `attachment_url`
- `payload`
- `fetched_at`

## normalized_notice
Unified notice view for downstream consumption.

Core fields:
- `notice_uid`
- `source_name`
- `source_notice_id`
- `security_code`
- `security_name`
- `title`
- `published_at`
- `detail_url`
- `attachment_url`
- `content_text`
- `metadata`

## event_candidate
First-pass event extracted from a normalized notice.

Core fields:
- `notice_uid`
- `event_type`
- `event_direction`
- `confidence`
- `rationale`
- `tags`
- `extracted_fields`
