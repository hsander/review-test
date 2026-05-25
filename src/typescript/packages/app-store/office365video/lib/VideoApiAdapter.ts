import type { VideoApiAdapter, VideoCallData } from "@calcom/types/VideoApiAdapter";

import getAppKeysFromSlug from "../../_utils/getAppKeysFromSlug";
import refreshOAuthTokens from "../../_utils/oauth/refreshOAuthTokens";

let client_id = "";
let client_secret = "";
  const o365AuthCredentials = credential.key as unknown as O365AuthCredentials;

  const refreshAccessToken = async (refreshToken: string) => {
    const response = await refreshOAuthTokens(
      async () =>
        await fetch("https://login.microsoftonline.com/common/oauth2/v2.0/token", {
          method: "POST",
          headers: { "Content-Type": "application/x-www-form-urlencoded" },
          body: new URLSearchParams({
            client_id,
            refresh_token: refreshToken,
            grant_type: "refresh_token",
            client_secret,
          }),
        }),
      "msteams",
      credential.userId
    );

    const responseBody = await handleErrorsJson<ITokenResponse>(response);
