import type { CredentialPayload } from "@calcom/types/Credential";

import getAppKeysFromSlug from "../../_utils/getAppKeysFromSlug";

export type ZohoToken = {
  scope: string;
          client_secret: this.client_secret,
          refresh_token: credentialKey.refresh_token,
        };
        const zohoCrmTokenInfo = await axios({
          method: "post",
          url: url,
          data: qs.stringify(formData),
          headers: {
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
          },
        });
        if (!zohoCrmTokenInfo.data.error) {
          // set expiry date as offset from current time.
          zohoCrmTokenInfo.data.expiryDate = Math.round(Date.now() + 60 * 60);