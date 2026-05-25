from sentry.issues.grouptype import GroupCategory, GroupType
from sentry.ratelimits.sliding_windows import Quota
from sentry.types.group import PriorityLevel
from sentry.workflow_engine.models import DataPacket
from sentry.workflow_engine.processors.detector import DetectorEvaluationResult, DetectorHandler


# TODO: This will be a stateful detector when we build that abstraction
class MetricAlertDetectorHandler(DetectorHandler[QuerySubscriptionUpdate]):
    def evaluate(
        self, data_packet: DataPacket[QuerySubscriptionUpdate]
    ) -> list[DetectorEvaluationResult]:
        # TODO: Implement
        return []


# Example GroupType and detector handler for metric alerts. We don't create these issues yet, but we'll use something