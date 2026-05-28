        organization: {
          create: {
            name,
            ...(IS_TEAM_BILLING_ENABLED ? { slug } : {}),
            metadata: {
              ...(IS_TEAM_BILLING_ENABLED ? { requestedSlug: slug } : {}),
              isOrganization: true,
              isOrganizationVerified: false,
              isOrganizationConfigured,