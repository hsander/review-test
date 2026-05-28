import { z } from "zod";

import authedProcedure from "../../../procedures/authedProcedure";
import { router } from "../../../trpc";
import { ZConnectedCalendarsInputSchema } from "./connectedCalendars.schema";

      return setDestinationCalendarHandler({ ctx, input });
    }),

  deleteCache: authedProcedure
    .input(z.object({ credentialId: z.number() }))
    .mutation(async ({ ctx, input }) => {
      const { deleteCacheHandler } = await import("./deleteCache.handler");
      return deleteCacheHandler({ ctx, input });
    }),
});