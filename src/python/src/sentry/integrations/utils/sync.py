from typing import TYPE_CHECKING

from sentry import features
from sentry.integrations.services.assignment_source import AssignmentSource
from sentry.integrations.services.integration import integration_service
from sentry.integrations.tasks.sync_assignee_outbound import sync_assignee_outbound
from sentry.models.group import Group

    if not assign:
        for group in affected_groups:
            GroupAssignee.objects.deassign(
                group,
                assignment_source=AssignmentSource.from_integration(integration),
            )

        return affected_groups

    users = user_service.get_many_by_email(emails=[email], is_verified=True)
        user_id = get_user_id(projects_by_user, group)
        user = users_by_id.get(user_id)
        if user:
            GroupAssignee.objects.assign(
                group,
                user,
                assignment_source=AssignmentSource.from_integration(integration),
            )
            groups_assigned.append(group)
        else:
            logger.info("assignee-not-found-inbound", extra=log_context)
    return groups_assigned


def sync_group_assignee_outbound(
    group: Group,
    user_id: int | None,
    assign: bool = True,
    assignment_source: AssignmentSource | None = None,
) -> None:
    from sentry.models.grouplink import GroupLink

    external_issue_ids = GroupLink.objects.filter(

    for external_issue_id in external_issue_ids:
        sync_assignee_outbound.apply_async(
            kwargs={
                "external_issue_id": external_issue_id,
                "user_id": user_id,
                "assign": assign,
                "assignment_source_dict": assignment_source.to_dict()
                if assignment_source
                else None,
            }
        )