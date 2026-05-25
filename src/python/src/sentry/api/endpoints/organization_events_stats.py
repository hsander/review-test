from sentry.api.api_publish_status import ApiPublishStatus
from sentry.api.base import region_silo_endpoint
from sentry.api.bases import OrganizationEventsV2EndpointBase
from sentry.constants import MAX_TOP_EVENTS
from sentry.models.dashboard_widget import DashboardWidget, DashboardWidgetTypes
from sentry.models.organization import Organization
                        status=400,
                    )
                elif top_events <= 0:
                    return Response({"detail": "If topEvents needs to be at least 1"}, status=400)

            comparison_delta = None
            if "comparisonDelta" in request.GET:
            zerofill_results: bool,
            comparison_delta: timedelta | None,
        ) -> SnubaTSResult | dict[str, SnubaTSResult]:
            if top_events > 0:
                if use_rpc:
                    return scoped_dataset.run_top_events_timeseries_query(
                        params=snuba_params,
                        query_string=query,
                        y_axes=query_columns,
                        raw_groupby=self.get_field_list(organization, request),
                        orderby=self.get_orderby(request),
                        limit=top_events,
                        equations=self.get_equation_list(organization, request),
                    )
                return scoped_dataset.top_events_timeseries(
                    timeseries_columns=query_columns,
                    selected_columns=self.get_field_list(organization, request),
                    equations=self.get_equation_list(organization, request),
                    user_query=query,
                return scoped_dataset.run_timeseries_query(
                    params=snuba_params,
                    query_string=query,
                    y_axes=query_columns,
                    referrer=referrer,
                    config=SearchResolverConfig(
                        auto_fields=False,
                )

            return scoped_dataset.timeseries_query(
                selected_columns=query_columns,
                query=query,
                snuba_params=snuba_params,
                rollup=rollup,