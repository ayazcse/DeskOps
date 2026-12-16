from datetime import timedelta
from ..models import SLAPolicy, Ticket
from ..extensions import db

PAUSED_STATUSES = {"Pending User", "Pending Vendor"}

DEFAULT_POLICIES = {
    "P1": (15, 240),
    "P2": (60, 480),
    "P3": (240, 1440),
    "P4": (480, 4320),
}

def seed_policies():
    for priority, (response, resolution) in DEFAULT_POLICIES.items():
        policy = SLAPolicy.query.filter_by(priority=priority).first()
        if not policy:
            db.session.add(SLAPolicy(priority=priority, response_minutes=response, resolution_minutes=resolution))
        else:
            policy.response_minutes, policy.resolution_minutes = response, resolution

def active_elapsed_minutes(ticket: Ticket, now=None):
    now = now or __import__('datetime').datetime.utcnow()
    elapsed = max(0, int((now - ticket.created_at).total_seconds() // 60))
    paused = ticket.sla_paused_minutes_total or 0
    if ticket.sla_paused_at:
        paused += max(0, int((now - ticket.sla_paused_at).total_seconds() // 60))
    return max(0, elapsed - paused)

def snapshot(ticket: Ticket, now=None):
    now = now or __import__('datetime').datetime.utcnow()
    policy = SLAPolicy.query.filter_by(priority=ticket.priority).first()
    if not policy:
        response_target, resolution_target = DEFAULT_POLICIES.get(ticket.priority, DEFAULT_POLICIES['P3'])
    else:
        response_target, resolution_target = policy.response_minutes, policy.resolution_minutes
    active_minutes = active_elapsed_minutes(ticket, now)
    response_met = ticket.first_response_at is not None
    if response_met:
        response_elapsed = max(0, int((ticket.first_response_at - ticket.created_at).total_seconds() // 60))
        # Pause time is subtracted conservatively; the demo stores total paused minutes per ticket.
        response_elapsed = max(0, response_elapsed - min(ticket.sla_paused_minutes_total or 0, response_elapsed))
        response_breached = response_elapsed > response_target
    else:
        effective_response_end = ticket.resolved_at if ticket.resolved_at else now
        response_elapsed = max(0, int((effective_response_end - ticket.created_at).total_seconds() // 60) - (ticket.sla_paused_minutes_total or 0))
        response_breached = response_elapsed > response_target
    resolution_done = ticket.resolved_at is not None or ticket.status == "Closed"
    if resolution_done and ticket.resolved_at:
        resolution_elapsed = max(0, int((ticket.resolved_at - ticket.created_at).total_seconds() // 60) - (ticket.sla_paused_minutes_total or 0))
    else:
        resolution_elapsed = active_minutes
    resolution_breached = resolution_elapsed > resolution_target
    response_remaining = max(0, response_target - response_elapsed) if not response_met and not resolution_done else 0
    resolution_remaining = max(0, resolution_target - resolution_elapsed) if not resolution_done else 0
    return {
        "response_target": response_target,
        "resolution_target": resolution_target,
        "response_met": response_met,
        "response_breached": response_breached,
        "resolution_breached": resolution_breached,
        "breached": response_breached or resolution_breached,
        "paused": bool(ticket.sla_paused_at),
        "response_remaining": response_remaining,
        "resolution_remaining": resolution_remaining,
        "active_elapsed": active_minutes,
        "response_elapsed": response_elapsed,
        "resolution_elapsed": resolution_elapsed,
    }

def format_minutes(minutes):
    minutes = int(minutes or 0)
    if minutes >= 1440:
        return f"{minutes // 1440}d {(minutes % 1440) // 60}h"
    if minutes >= 60:
        return f"{minutes // 60}h {minutes % 60}m"
    return f"{minutes}m"
