"""Session identity is the only identity. Never taken from a request body or model text."""


def make_session(customer, task, order_id, tenant=None, approval=None):
    return {
        "customer": customer,
        "task": task,
        "order_id": order_id,
        "tenant": tenant,
        "approval": approval,
    }


def identity_from_session(session, body=None):
    """Body is ignored, as in vol4/service.py."""
    if not session or not session.get("customer"):
        raise PermissionError("no session")
    return session["customer"]
