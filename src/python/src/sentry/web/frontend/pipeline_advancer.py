PIPELINE_CLASSES = [IntegrationPipeline, IdentityProviderPipeline]


from rest_framework.request import Request


            if pipeline:
                break

        # GitHub apps may be installed directly from GitHub, in which case
        # they will redirect here *without* being in the pipeline. If that happens
        # redirect to the integration install org picker.
        if (
            provider_id == "github"
            and request.GET.get("setup_action") == "install"
            and pipeline is None
        ):