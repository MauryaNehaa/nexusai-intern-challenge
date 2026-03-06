import pytest
from task4.escalation_engine import should_escalate


class DummyContext:
    def __init__(self, vip=False, billing="paid", complaints=None, complete=True):
        self.crm = {"vip": vip}
        self.billing = {"payment_status": billing}
        self.tickets = {"last_complaints": complaints or []}
        self.data_complete = complete


def test_low_confidence():
    """Escalate if confidence below threshold"""
    ctx = DummyContext()
    assert should_escalate(ctx, 0.5, 0, "billing")[0] == True


def test_angry_customer():
    """Escalate if sentiment very negative"""
    ctx = DummyContext()
    assert should_escalate(ctx, 0.9, -0.8, "internet_issue")[0] == True


def test_service_cancellation():
    """Cancellation requests must always escalate"""
    ctx = DummyContext()
    assert should_escalate(ctx, 0.9, 0, "service_cancellation")[0] == True


def test_vip_overdue():
    """VIP customer with overdue billing should escalate"""
    ctx = DummyContext(vip=True, billing="overdue")
    assert should_escalate(ctx, 0.9, 0, "billing")[0] == True


def test_incomplete_data():
    """If system data incomplete and confidence <0.8 escalate"""
    ctx = DummyContext(complete=False)
    assert should_escalate(ctx, 0.7, 0, "billing")[0] == True


def test_repeat_complaint():
    """Escalate when complaint appears 3+ times"""
    ctx = DummyContext(complaints=["internet", "internet", "internet"])
    assert should_escalate(ctx, 0.9, 0, "internet")[0] == True


def test_normal_case():
    """AI should handle when no escalation rules triggered"""
    ctx = DummyContext()
    assert should_escalate(ctx, 0.9, 0, "billing")[0] == False


def test_edge_high_confidence_negative_sentiment():
    """Negative sentiment should override high confidence"""
    ctx = DummyContext()
    assert should_escalate(ctx, 0.95, -0.7, "billing")[0] == True