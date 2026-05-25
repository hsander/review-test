from __future__ import annotations

import logging
from datetime import datetime

from django.db.models import Q

from sentry.monitors.logic.incidents import try_incident_threshold
from sentry.monitors.models import CheckInStatus, MonitorCheckIn, MonitorEnvironment

logger = logging.getLogger(__name__)


def mark_failed(
    failed_checkin: MonitorCheckIn,
    monitor_env.refresh_from_db()

    # Create incidents + issues
    return try_incident_threshold(failed_checkin, failure_issue_threshold, received)