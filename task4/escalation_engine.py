from typing import Tuple


def should_escalate(context, confidence_score: float, sentiment_score: float, intent: str) -> Tuple[bool, str]:

    # Rule 1: low confidence
    if confidence_score < 0.65:
        return True, "low_confidence"

    # Rule 2: angry customer
    if sentiment_score < -0.6:
        return True, "angry_customer"

    # Rule 4: service cancellation always escalates
    if intent == "service_cancellation":
        return True, "service_cancellation"

    # Rule 5: VIP customer with overdue billing
    if context.crm and context.billing:
        if context.crm.get("vip") and context.billing.get("payment_status") == "overdue":
            return True, "vip_billing_issue"

    # Rule 6: incomplete data and low confidence
    if not context.data_complete and confidence_score < 0.80:
        return True, "incomplete_data"

    # Rule 3: repeat complaint
    complaints = context.tickets.get("last_complaints", [])
    if complaints.count(intent) >= 3:
        return True, "repeat_complaint"

    return False, "handle_with_ai"