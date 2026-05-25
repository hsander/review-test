import { WEBAPP_URL } from "@calcom/lib/constants";
import prisma from "@calcom/prisma";

import createOAuthAppCredential from "../../_utils/createOAuthAppCredential";
import getInstalledAppPath from "../../_utils/getInstalledAppPath";
import config from "../config.json";
import { getWebexAppKeys } from "../lib/getWebexAppKeys";
