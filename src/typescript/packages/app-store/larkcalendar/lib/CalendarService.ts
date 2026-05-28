} from "@calcom/types/Calendar";
import type { CredentialPayload } from "@calcom/types/Credential";

import { handleLarkError, isExpired, LARK_HOST } from "../common";
import type {
  CreateAttendeesResp,
    }
    try {
      const appAccessToken = await getAppAccessToken();
      const resp = await fetch(`${this.url}/authen/v1/refresh_access_token`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${appAccessToken}`,
          "Content-Type": "application/json; charset=utf-8",
        },
        body: JSON.stringify({
          grant_type: "refresh_token",
          refresh_token: refreshToken,
        }),
      });

      const data = await handleLarkError<RefreshTokenResp>(resp, this.log);
      this.log.debug(