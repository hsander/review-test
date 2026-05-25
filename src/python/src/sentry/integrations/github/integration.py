import re
from collections.abc import Collection, Mapping, Sequence
from typing import Any
from urllib.parse import parse_qsl

from django.http import HttpResponse
from django.urls import reverse
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from rest_framework.request import Request
from sentry import features, options
from sentry.api.utils import generate_organization_url
from sentry.constants import ObjectStatus
from sentry.http import safe_urlopen, safe_urlread
from sentry.identity.github import GitHubIdentityProvider, get_user_info
from sentry.integrations import (
    FeatureDescription,
    IntegrationFeatures,
from sentry.tasks.integrations.github.constants import RATE_LIMITED_MESSAGE
from sentry.tasks.integrations.link_all_repos import link_all_repos
from sentry.utils import metrics
from sentry.utils.http import absolute_uri
from sentry.web.helpers import render_to_response

from .client import GitHubAppsClient, GitHubClientMixin
ERR_INTEGRATION_EXISTS_ON_ANOTHER_ORG = _(
    "It seems that your GitHub account has been installed on another Sentry organization. Please uninstall and try again."
)
ERR_INTEGRATION_INVALID_INSTALLATION_REQUEST = _(
    "We could not verify the authenticity of the installation request. We recommend restarting the installation process."
)
ERR_INTEGRATION_PENDING_DELETION = _(
    "It seems that your Sentry organization has an installation pending deletion. Please wait ~15min for the uninstall to complete and try again."
)
    return f"{account_type}:{name} {query}".encode()


def error(
    request,
    org,
    error_short="Invalid installation request.",
    error_long=ERR_INTEGRATION_INVALID_INSTALLATION_REQUEST,
):
    return render_to_response(
        "sentry/integrations/github-integration-failed.html",
        context={
            "error": error_long,
            "payload": {
                "success": False,
                "data": {"error": _(error_short)},
            },
            "document_origin": get_document_origin(org),
        },
        request=request,
    )


def get_document_origin(org) -> str:
    if org and features.has("organizations:customer-domains", org.organization):
        return f'"{generate_organization_url(org.organization.slug)}"'
    return "document.origin"


# Github App docs and list of available endpoints
# https://docs.github.com/en/rest/apps/installations
# https://docs.github.com/en/rest/overview/endpoints-available-for-github-apps
        )

    def get_pipeline_views(self) -> Sequence[PipelineView]:
        return [OAuthLoginView(), GitHubInstallation()]

    def get_installation_info(self, installation_id: str) -> Mapping[str, Any]:
        client = self.get_client()
        )


class OAuthLoginView(PipelineView):
    def dispatch(self, request: Request, pipeline) -> HttpResponse:
        self.determine_active_organization(request)

        ghip = GitHubIdentityProvider()
        github_client_id = ghip.get_oauth_client_id()
        github_client_secret = ghip.get_oauth_client_secret()

        installation_id = request.GET.get("installation_id")
        if installation_id:
            pipeline.bind_state("installation_id", installation_id)

        if not request.GET.get("state"):
            state = pipeline.signature

            redirect_uri = absolute_uri(
                reverse("sentry-extension-setup", kwargs={"provider_id": "github"})
            )
            return self.redirect(
                f"{ghip.get_oauth_authorize_url()}?client_id={github_client_id}&state={state}&redirect_uri={redirect_uri}"
            )

        # At this point, we are past the GitHub "authorize" step
        if request.GET.get("state") != pipeline.signature:
            return error(request, self.active_organization)

        # similar to OAuth2CallbackView.get_token_params
        data = {
            "code": request.GET.get("code"),
            "client_id": github_client_id,
            "client_secret": github_client_secret,
        }

        # similar to OAuth2CallbackView.exchange_token
        req = safe_urlopen(url=ghip.get_oauth_access_token_url(), data=data)

        try:
            body = safe_urlread(req).decode("utf-8")
            payload = dict(parse_qsl(body))
        except Exception:
            payload = {}

        if "access_token" not in payload:
            return error(request, self.active_organization)

        authenticated_user_info = get_user_info(payload["access_token"])
        if "login" not in authenticated_user_info:
            return error(request, self.active_organization)

        pipeline.bind_state("github_authenticated_user", authenticated_user_info["login"])
        return pipeline.next_step()


class GitHubInstallation(PipelineView):
    def get_app_url(self) -> str:
        name = options.get("github-app.name")
        return f"https://github.com/apps/{slugify(name)}"

    def dispatch(self, request: Request, pipeline: Pipeline) -> HttpResponse:
        installation_id = request.GET.get(
            "installation_id", pipeline.fetch_state("installation_id")
        )
        if installation_id is None:
            return self.redirect(self.get_app_url())

        pipeline.bind_state("installation_id", installation_id)
        self.determine_active_organization(request)

        integration_pending_deletion_exists = False
            ).exists()

        if integration_pending_deletion_exists:
            return error(
                request,
                self.active_organization,
                error_short="GitHub installation pending deletion.",
                error_long=ERR_INTEGRATION_PENDING_DELETION,
            )

        try:
            # We want to limit GitHub integrations to 1 organization
            installations_exist = OrganizationIntegration.objects.filter(
                integration=Integration.objects.get(external_id=installation_id)
            ).exists()

        except Integration.DoesNotExist:
            return pipeline.next_step()

        if installations_exist:
            return error(
                request,
                self.active_organization,
                error_short="Github installed on another Sentry organization.",
                error_long=ERR_INTEGRATION_EXISTS_ON_ANOTHER_ORG,
            )

        # OrganizationIntegration does not exist, but Integration does exist.
        try:
            integration = Integration.objects.get(
                external_id=installation_id, status=ObjectStatus.ACTIVE
            )
        except Integration.DoesNotExist:
            return error(request, self.active_organization)

        # Check that the authenticated GitHub user is the same as who installed the app.
        if (
            pipeline.fetch_state("github_authenticated_user")
            != integration.metadata["sender"]["login"]
        ):
            return error(request, self.active_organization)

        return pipeline.next_step()