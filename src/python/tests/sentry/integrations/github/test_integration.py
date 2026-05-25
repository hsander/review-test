from django.urls import reverse

import sentry
from sentry.api.utils import generate_organization_url
from sentry.constants import ObjectStatus
from sentry.integrations.github import (
from sentry.silo.base import SiloMode
from sentry.testutils.cases import IntegrationTestCase
from sentry.testutils.silo import assume_test_silo_mode, control_silo_test
from sentry.utils.cache import cache

TREE_RESPONSES = {
        self.gh_org = "Test-Organization"
        pp = 1

        responses.add(
            responses.POST,
            self.base_url + f"/app/installations/{self.installation_id}/access_tokens",
        redirect = urlparse(resp["Location"])
        assert redirect.scheme == "https"
        assert redirect.netloc == "github.com"
        assert redirect.path == "/apps/sentry-test-app"

        # App installation ID is provided
            "{}?{}".format(self.setup_path, urlencode({"installation_id": self.installation_id}))
        )

        auth_header = responses.calls[0].request.headers["Authorization"]
        assert auth_header == "Bearer jwt_token_1"

        self.assertDialogSuccess(resp)
            ),
            urlencode({"installation_id": self.installation_id}),
        )
        with self.feature({"organizations:customer-domains": [self.organization_2.slug]}):
            resp = self.client.get(self.init_path_2)
            self.assertTemplateUsed(resp, "sentry/integrations/github-integration-failed.html")
            assert (
                b'{"success":false,"data":{"error":"Github installed on another Sentry organization."}}'

        # Try again and should be successful
        resp = self.client.get(self.init_path_2)
        self.assertDialogSuccess(resp)
        integration = Integration.objects.get(external_id=self.installation_id)
        assert integration.provider == "github"
        resp = self.client.get(
            "{}?{}".format(self.setup_path, urlencode({"installation_id": self.installation_id}))
        )
        assert b"The GitHub installation could not be found." in resp.content

    @responses.activate
    def test_disable_plugin_when_fully_migrated(self):
            resp = self.client.get(
                "{}?{}".format(self.init_path, urlencode({"installation_id": self.installation_id}))
            )

        assert resp.status_code == 200
        self.assertTemplateUsed(resp, "sentry/integrations/github-integration-failed.html")
        resp = self.client.get(
            "{}?{}".format(self.init_path, urlencode({"installation_id": self.installation_id}))
        )
        self.assertDialogSuccess(resp)
        integration = Integration.objects.get(external_id=self.installation_id)
        assert integration.provider == "github"