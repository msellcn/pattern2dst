from __future__ import annotations


def run(case_id: str, evidence_pack: dict, settings) -> dict:
    issues = list(evidence_pack.get("issues", []))

    if any(str(item).startswith("MISSING_FILE") for item in issues):
        status = "NEED_MORE_INPUT"
        required_actions = ["补充缺失原始图片"]
    elif issues:
        status = "ENGINEER_REVIEW"
        required_actions = ["检查 Evidence Pack 生成异常"]
    else:
        status = "USER_REVIEW"
        required_actions = ["人工确认当前结果"]

    return {
        "case_id": case_id,
        "status": status,
        "blocking_reasons": issues,
        "confidence_summary": {
            "overall": 0.5 if status != "USER_REVIEW" else 0.8
        },
        "required_actions": required_actions,
        "assigned_to": "",
        "history": [
            {
                "event": "review_initialized",
                "status": status,
            }
        ],
        "version": 1,
    }
