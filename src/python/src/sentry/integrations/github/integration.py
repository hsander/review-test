import re
from collections.abc import Collection, Mapping, Sequence
from typing import Any

from django.http import HttpResponse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from rest_framework.request import Request
from sentry import features, options
from sentry.api.utils import generate_organization_url
from sentry.constants import ObjectStatus
from sentry.integrations import (
    FeatureDescription,
    IntegrationFeatures,
from sentry.tasks.integrations.github.constants import RATE_LIMITED_MESSAGE
from sentry.tasks.integrations.link_all_repos import link_all_repos
from sentry.utils import metrics
from sentry.web.helpers import render_to_response

from .client import GitHubAppsClient, GitHubClientMixin
ERR_INTEGRATION_EXISTS_ON_ANOTHER_ORG = _(
    "It seems that your GitHub account has been installed on another Sentry organization. Please uninstall and try again."
)
ERR_INTEGRATION_PENDING_DELETION = _(
    "It seems that your Sentry organization has an installation pending deletion. Please wait ~15min for the uninstall to complete and try again."
)
    return f"{account_type}:{name} {query}".encode()


# Github App docs and list of available endpoints
# https://docs.github.com/en/rest/apps/installations
# https://docs.github.com/en/rest/overview/endpoints-available-for-github-apps
        )

    def get_pipeline_views(self) -> Sequence[PipelineView]:
        return [GitHubInstallation()]

    def get_installation_info(self, installation_id: str) -> Mapping[str, Any]:
        client = self.get_client()
        )


class GitHubInstallation(PipelineView):
    def get_app_url(self) -> str:
        name = options.get("github-app.name")
        return f"https://github.com/apps/{slugify(name)}"

    def dispatch(self, request: Request, pipeline: Pipeline) -> HttpResponse:
        if "installation_id" not in request.GET:
            return self.redirect(self.get_app_url())

        self.determine_active_organization(request)

        integration_pending_deletion_exists = False
            ).exists()

        if integration_pending_deletion_exists:
            document_origin = "document.origin"
            if self.active_organization and features.has(
                "organizations:customer-domains", self.active_organization.organization
            ):
                document_origin = (
                    f'"{generate_organization_url(self.active_organization.organization.slug)}"'
                )
            return render_to_response(
                "sentry/integrations/github-integration-failed.html",
                context={
                    "error": ERR_INTEGRATION_PENDING_DELETION,
                    "payload": {
                        "success": False,
                        "data": {"error": _("GitHub installation pending deletion.")},
                    },
                    "document_origin": document_origin,
                },
                request=request,
            )

        try:
            # We want to limit GitHub integrations to 1 organization
            installations_exist = OrganizationIntegration.objects.filter(
                integration=Integration.objects.get(external_id=request.GET["installation_id"])
            ).exists()

        except Integration.DoesNotExist:
            pipeline.bind_state("installation_id", request.GET["installation_id"])
            return pipeline.next_step()

        if installations_exist:
            document_origin = "document.origin"
            if self.active_organization and features.has(
                "organizations:customer-domains", self.active_organization.organization
            ):
                document_origin = (
                    f'"{generate_organization_url(self.active_organization.organization.slug)}"'
                )
            return render_to_response(
                "sentry/integrations/github-integration-failed.html",
                context={
                    "error": ERR_INTEGRATION_EXISTS_ON_ANOTHER_ORG,
                    "payload": {
                        "success": False,
                        "data": {"error": _("Github installed on another Sentry organization.")},
                    },
                    "document_origin": document_origin,
                },
                request=request,
            )

        # OrganizationIntegration does not exist, but Integration does exist.
        pipeline.bind_state("installation_id", request.GET["installation_id"])
        return pipeline.next_step()