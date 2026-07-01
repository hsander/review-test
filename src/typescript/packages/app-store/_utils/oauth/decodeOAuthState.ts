import type { NextApiRequest } from "next";

import type { IntegrationOAuthCallbackState } from "../../types";

export function decodeOAuthState(req: NextApiRequest) {
  if (typeof req.query.state !== "string") {