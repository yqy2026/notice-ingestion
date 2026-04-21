from __future__ import annotations

from notice_ingestion.models import EventCandidate, NormalizedNotice


KEYWORD_TO_EVENT = {
    "回购": "share_buyback",
    "减持": "share_reduction",
    "增持": "share_increase",
    "业绩预告": "earnings_preannouncement",
    "重大合同": "major_contract",
    "股权激励": "equity_incentive",
}


def classify_notice(notice: NormalizedNotice) -> EventCandidate | None:
    for keyword, event_type in KEYWORD_TO_EVENT.items():
        if keyword in notice.title:
            return EventCandidate(
                notice_uid=notice.notice_uid,
                event_type=event_type,
                confidence=0.6,
                rationale=f"matched title keyword: {keyword}",
                tags=[keyword],
            )
    return None
