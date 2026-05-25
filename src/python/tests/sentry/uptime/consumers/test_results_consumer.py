import abc
import uuid
from datetime import datetime, timedelta, timezone
from hashlib import md5
from typing import Literal

import pytest
from arroyo import Message
from arroyo.backends.kafka import KafkaPayload
from arroyo.processing.strategies import ProcessingStrategy
from arroyo.types import BrokerValue, Partition, Topic
from django.test import override_settings
from sentry_kafka_schemas.schema_types.uptime_results_v1 import (
    CHECKSTATUS_FAILURE,
from sentry.constants import DataCategory
from sentry.models.group import Group, GroupStatus
from sentry.testutils.abstract import Abstract
from sentry.testutils.helpers.datetime import freeze_time
from sentry.testutils.helpers.options import override_options
from sentry.uptime.consumers.eap_converter import convert_uptime_result_to_trace_items
from sentry.uptime.consumers.results_consumer import (
    UptimeResultsStrategyFactory,
)
from sentry.uptime.types import IncidentStatus, UptimeMonitorMode
from sentry.utils import json
from tests.sentry.uptime.subscriptions.test_tasks import ConfigPusherTestMixin


        assert group_1 == [result_1, result_2]
        assert group_2 == [result_3]


class ProcessResultParallelTest(ProcessResultTest):
    strategy_processing_mode = "parallel"