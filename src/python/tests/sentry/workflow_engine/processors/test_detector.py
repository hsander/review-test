import unittest
from unittest import mock

from sentry.issues.grouptype import GroupCategory, GroupType
from sentry.issues.status_change_message import StatusChangeMessage
from sentry.testutils.abstract import Abstract
from sentry.testutils.cases import TestCase
from sentry.workflow_engine.models import DataPacket, Detector, DetectorState
from sentry.workflow_engine.processors.detector import (
    DetectorEvaluationResult,
    get_redis_client,
    process_detectors,
)
from sentry.workflow_engine.types import DetectorPriorityLevel
from tests.sentry.issues.test_grouptype import BaseGroupTypeTest


class TestProcessDetectors(BaseGroupTypeTest):
    def setUp(self):
        super().setUp()

        class NoHandlerGroupType(GroupType):
            type_id = 1
            category = GroupCategory.METRIC_ALERT.value

        class MockDetectorHandler(DetectorHandler[dict]):
            def evaluate(self, data_packet: DataPacket[dict]) -> list[DetectorEvaluationResult]:
                return [DetectorEvaluationResult(None, True, DetectorPriorityLevel.HIGH)]

        class HandlerGroupType(GroupType):
            type_id = 2
            category = GroupCategory.METRIC_ALERT.value
            detector_handler = MockDetectorHandler

        class MockDetectorStateHandler(DetectorHandler[dict]):
            def evaluate(self, data_packet: DataPacket[dict]) -> list[DetectorEvaluationResult]:
                group_keys = data_packet.packet.get("group_keys", [None])
                return [
                    DetectorEvaluationResult(
                        group_key,
                        True,
                        DetectorPriorityLevel.HIGH,
                    )
                    for group_key in group_keys
                ]

        class HandlerStateGroupType(GroupType):
            type_id = 3
            slug = "handler_with_state"
        self.handler_type = HandlerGroupType
        self.handler_state_type = HandlerStateGroupType

    def build_data_packet(self, **kwargs):
        query_id = "1234"
        return DataPacket[dict](query_id, {"query_id": query_id, "some": "data", **kwargs})

    def test(self):
        detector = self.create_detector(type=self.handler_type.slug)
        assert results == [
            (
                detector,
                [DetectorEvaluationResult(None, True, DetectorPriorityLevel.HIGH)],
            )
        ]

    def test_state_results(self):
        detector = self.create_detector(type=self.handler_state_type.slug)
        data_packet = self.build_data_packet()
        results = process_detectors(data_packet, [detector])
        result = DetectorEvaluationResult(
            None,
            True,
            DetectorPriorityLevel.HIGH,
        )
        assert results == [
            (
                detector,
                [result],
            )
        ]

    def test_state_results_multi_group(self):
        detector = self.create_detector(type=self.handler_state_type.slug)
        data_packet = self.build_data_packet(group_keys=["group_1", "group_2"])
        results = process_detectors(data_packet, [detector])
        result_1 = DetectorEvaluationResult(
            "group_1",
            True,
            DetectorPriorityLevel.HIGH,
        )
        result_2 = DetectorEvaluationResult(
            "group_2",
            True,
            DetectorPriorityLevel.HIGH,
        )
        assert results == [
            (
                detector,
                [result_1, result_2],
            )
        ]

    def test_state_results_multi_group_dupe(self):
        detector = self.create_detector(type=self.handler_state_type.slug)
        data_packet = self.build_data_packet(group_keys=["dupe", "dupe"])
        with mock.patch("sentry.workflow_engine.processors.detector.logger") as mock_logger:
            results = process_detectors(data_packet, [detector])
            assert mock_logger.error.call_args[0][0] == "Duplicate detector state group keys found"
        result = DetectorEvaluationResult(
            "dupe",
            True,
            DetectorPriorityLevel.HIGH,
        )
        assert results == [
            (
                detector,
                [result, result],
            )
        ]

    def test_no_issue_type(self):
        detector = self.create_detector(type="invalid slug")
        assert results == []


class MockDetectorStateHandler(StatefulDetectorHandler[dict]):
    counter_names = ["test1", "test2"]

    def get_dedupe_value(self, data_packet: DataPacket[dict]) -> int:
        return data_packet.packet.get("dedupe", 0)

    def get_group_key_values(self, data_packet: DataPacket[dict]) -> dict[str, int]:
        return data_packet.packet.get("group_vals", {})


class TestKeyBuilders(unittest.TestCase):
    )


class StatefulDetectorHandlerTestMixin(TestCase):
    __test__ = Abstract(__module__, __qualname__)

    def setUp(self):
        super().setUp()
        self.sm_comp_patcher = mock.patch.object(
            StatusChangeMessage, "__eq__", status_change_comparator
        )
        self.sm_comp_patcher.__enter__()

    def tearDown(self):
        super().tearDown()
        self.sm_comp_patcher.__exit__(None, None, None)

    def build_handler(self, detector: Detector | None = None) -> MockDetectorStateHandler:
        if detector is None:
            detector = self.create_detector(
                workflow_condition_group=self.create_data_condition_group()
            )
            self.create_data_condition(
                condition="gt",
                comparison=5,
                condition_result=DetectorPriorityLevel.HIGH,
                condition_group=detector.workflow_condition_group,
            )
        return MockDetectorStateHandler(detector)

    def assert_updates(self, handler, group_key, dedupe_value, counter_updates, active, priority):
        if dedupe_value is not None:
            assert handler.dedupe_updates.get(group_key) == dedupe_value
        else:
            assert group_key not in handler.dedupe_updates
        if counter_updates is not None:
            assert handler.counter_updates.get(group_key) == counter_updates
        else:
            assert group_key not in handler.counter_updates
        if active is not None or priority is not None:
            assert handler.state_updates.get(group_key) == (active, priority)
        else:
            assert group_key not in handler.state_updates


class TestGetStateData(StatefulDetectorHandlerTestMixin):
    def test_new(self):
        handler = self.build_handler()
        key = "test_key"
        }


class TestCommitStateUpdateData(StatefulDetectorHandlerTestMixin):
    def test(self):
        handler = self.build_handler()
        redis = get_redis_client()
        assert redis.get(counter_key_2) == "20"


class TestEvaluate(StatefulDetectorHandlerTestMixin):
    def test(self):
        handler = self.build_handler()
        assert handler.evaluate(DataPacket("1", {"dedupe": 1})) == []
        assert handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 6}})) == [
            DetectorEvaluationResult(
                group_key="val1",
                is_active=True,
                priority=DetectorPriorityLevel.HIGH,
            )
        ]
        self.assert_updates(handler, "val1", 2, {}, True, DetectorPriorityLevel.HIGH)

    def test_above_below_threshold(self):
        handler = self.build_handler()
        assert handler.evaluate(DataPacket("1", {"dedupe": 1, "group_vals": {"val1": 0}})) == []
        handler.commit_state_updates()
        assert handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 6}})) == [
            DetectorEvaluationResult(
                group_key="val1",
                is_active=True,
                priority=DetectorPriorityLevel.HIGH,
            )
        ]
        handler.commit_state_updates()
        assert handler.evaluate(DataPacket("1", {"dedupe": 3, "group_vals": {"val1": 6}})) == []
        handler.commit_state_updates()
        assert handler.evaluate(DataPacket("1", {"dedupe": 4, "group_vals": {"val1": 0}})) == [
            DetectorEvaluationResult(
                group_key="val1",
                is_active=False,
                result=StatusChangeMessage(
                ),
                priority=DetectorPriorityLevel.OK,
            )
        ]

    def test_no_condition_group(self):
        detector = self.create_detector()
        handler = MockDetectorStateHandler(detector)
        with mock.patch("sentry.workflow_engine.processors.detector.metrics") as mock_metrics:
            assert (
                handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 100}})) == []
            )
            mock_metrics.incr.assert_called_once_with(
                "workflow_engine.detector.skipping_invalid_condition_group"
    def test_results_on_change(self):
        handler = self.build_handler()
        result = handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 100}}))
        assert result == [
            DetectorEvaluationResult(
                group_key="val1",
                is_active=True,
                priority=DetectorPriorityLevel.HIGH,
            )
        ]
        self.assert_updates(handler, "val1", 2, {}, True, DetectorPriorityLevel.HIGH)
        handler.commit_state_updates()
        # This detector is already active, so no status change occurred. Should be no result
        assert handler.evaluate(DataPacket("1", {"dedupe": 3, "group_vals": {"val1": 200}})) == []

    def test_dedupe(self):
        handler = self.build_handler()
        result = handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 8}}))
        assert result == [
            DetectorEvaluationResult(
                group_key="val1",
                is_active=True,
                priority=DetectorPriorityLevel.HIGH,
            )
        ]
        self.assert_updates(handler, "val1", 2, {}, True, DetectorPriorityLevel.HIGH)
        handler.commit_state_updates()
        with mock.patch("sentry.workflow_engine.processors.detector.metrics") as mock_metrics:
            assert handler.evaluate(DataPacket("1", {"dedupe": 2, "group_vals": {"val1": 0}})) == []
            mock_metrics.incr.assert_called_once_with(
                "workflow_engine.detector.skipping_already_processed_update"
            )
        self.assert_updates(handler, "val1", None, None, None, None)


class TestEvaluateGroupKeyValue(StatefulDetectorHandlerTestMixin):
    def test_dedupe(self):
        handler = self.build_handler()
        with mock.patch("sentry.workflow_engine.processors.detector.metrics") as mock_metrics:
            expected_result = DetectorEvaluationResult(
                "group_key",
                True,
                DetectorPriorityLevel.HIGH,
            )
            assert (
                handler.evaluate_group_key_value(