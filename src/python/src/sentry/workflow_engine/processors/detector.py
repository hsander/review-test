from sentry.issues.producer import PayloadType, produce_occurrence_to_kafka
from sentry.issues.status_change_message import StatusChangeMessage
from sentry.models.group import GroupStatus
from sentry.utils import metrics, redis
from sentry.utils.function_cache import cache_func_for_models
from sentry.utils.iterators import chunked

def process_detectors(
    data_packet: DataPacket, detectors: list[Detector]
) -> list[tuple[Detector, list[DetectorEvaluationResult]]]:
    results = []

    for detector in detectors:
            continue

        detector_results = handler.evaluate(data_packet)
        detector_group_keys = set()

        for result in detector_results:
            if result.group_key in detector_group_keys:
                # This shouldn't happen - log an error and continue on, but we should investigate this.
                logger.error(
                    "Duplicate detector state group keys found",
                    extra={
                        "detector_id": detector.id,
                        "group_key": result.group_key,
                    },
                )
                continue

            if result.result is not None:
                create_issue_occurrence_from_result(result)

            detector_group_keys.add(result.group_key)

        if detector_results:
            results.append((detector, detector_results))

            self.conditions = []

    @abc.abstractmethod
    def evaluate(self, data_packet: DataPacket[T]) -> list[DetectorEvaluationResult]:
        pass

    def commit_state_updates(self):
        """
        pass

    def build_fingerprint(self, group_key) -> list[str]:
        """
        Builds a fingerprint to uniquely identify a detected issue
            )
        return results

    def evaluate(self, data_packet: DataPacket[T]) -> list[DetectorEvaluationResult]:
        """
        Evaluates a given data packet and returns a list of `DetectorEvaluationResult`.
        There will be one result for each group key result in the packet, unless the
        dedupe_value = self.get_dedupe_value(data_packet)
        group_values = self.get_group_key_values(data_packet)
        all_state_data = self.get_state_data(list(group_values.keys()))
        results = []
        for group_key, group_value in group_values.items():
            result = self.evaluate_group_key_value(
                group_key, group_value, all_state_data[group_key], dedupe_value
            )
            if result:
                results.append(result)
        return results

    def evaluate_group_key_value(
            is_active = new_status != DetectorPriorityLevel.OK
            self.enqueue_state_update(group_key, is_active, new_status)
            event_data = None
            result = None
            if new_status == DetectorPriorityLevel.OK:
                # If we've determined that we're now ok, we just want to resolve the issue
                result = StatusChangeMessage(
                    new_status=GroupStatus.RESOLVED,
                    new_substatus=None,
                )

            # TODO: Add hook here for generating occurrence
            return DetectorEvaluationResult(
                group_key=group_key,
                is_active=is_active,