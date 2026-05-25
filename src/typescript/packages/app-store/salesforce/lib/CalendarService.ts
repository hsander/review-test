import type { TokenResponse } from "jsforce";
import jsforce from "jsforce";
import { RRule } from "rrule";

import { getLocation } from "@calcom/lib/CalEventParser";
import { WEBAPP_URL } from "@calcom/lib/constants";
import type { CredentialPayload } from "@calcom/types/Credential";

import getAppKeysFromSlug from "../../_utils/getAppKeysFromSlug";

type ExtendedTokenResponse = TokenResponse & {
  instance_url: string;
  INVALID_EVENTWHOIDS: "INVALID_FIELD: No such column 'EventWhoIds' on sobject of type Event",
};

export default class SalesforceCalendarService implements Calendar {
  private integrationName = "";
  private conn: Promise<jsforce.Connection>;

    const credentialKey = credential.key as unknown as ExtendedTokenResponse;

    return new jsforce.Connection({
      clientId: consumer_key,
      clientSecret: consumer_secret,