import type { Team, User, Membership } from "@prisma/client";
import { describe, expect, it } from "vitest";

import prisma from "@calcom/prisma";

import { InsightsBookingService } from "../../service/insightsBooking";

// Helper function to create unique test data
async function createTestData({
  teamRole = MembershipRole.MEMBER,
      });

      const conditions = await service.getAuthorizationConditions();
      expect(conditions).toEqual({ id: -1 });
    });

    it("should return NOTHING for non-owner/admin user", async () => {
      });

      const conditions = await service.getAuthorizationConditions();
      expect(conditions).toEqual({ id: -1 });

      // Clean up
      await prisma.membership.delete({
      });

      const conditions = await service.getAuthorizationConditions();
      expect(conditions).toEqual({
        AND: [
          {
            userId: testData.user.id,
            teamId: null,
          },
        ],
      });

      await testData.cleanup();
    });
      });

      const conditions = await service.getAuthorizationConditions();
      expect(conditions).toEqual({
        AND: [
          {
            OR: [
              {
                teamId: testData.team.id,
                isTeamBooking: true,
              },
              {
                userId: {
                  in: [testData.user.id],
                },
                isTeamBooking: false,
              },
            ],
          },
        ],
      });

      // Clean up
      await testData.cleanup();

      const conditions = await service.getAuthorizationConditions();

      expect(conditions).toEqual({
        AND: [
          {
            OR: [
              {
                teamId: {
                  in: [testData.org.id, testData.team.id, team2.id, team3.id],
                },
                isTeamBooking: true,
              },
              {
                userId: {
                  in: [testData.user.id, user2.id, user3.id],
                },
                isTeamBooking: false,
              },
            ],
          },
        ],
      });

      await testData.cleanup();
    });
      });

      const conditions = await service.getFilterConditions();
      expect(conditions).toEqual({
        AND: [
          {
            OR: [{ eventTypeId: testData.eventType.id }, { eventParentId: testData.eventType.id }],
          },
        ],
      });

      await testData.cleanup();
    });
      });

      const conditions = await service.getFilterConditions();
      expect(conditions).toEqual({
        AND: [
          {
            userId: testData.user.id,
          },
        ],
      });

      await testData.cleanup();
    });
      });

      const conditions = await service.getFilterConditions();
      expect(conditions).toEqual({
        AND: [
          {
            OR: [{ eventTypeId: testData.eventType.id }, { eventParentId: testData.eventType.id }],
          },
          {
            userId: testData.user.id,
          },
        ],
      });

      await testData.cleanup();
    });
  });

  describe("Caching", () => {
    it("should cache authorization conditions", async () => {
      const testData = await createTestData({
        teamRole: MembershipRole.OWNER,
        orgRole: MembershipRole.OWNER,
      });

      const service = new InsightsBookingService({
        prisma,
        options: {
          scope: "user",
          userId: testData.user.id,
          orgId: testData.org.id,
        },
      });

      // First call should build conditions
      const conditions1 = await service.getAuthorizationConditions();
      expect(conditions1).toEqual({
        AND: [
          {
            userId: testData.user.id,
            teamId: null,
          },
        ],
      });

      // Second call should use cached conditions
      const conditions2 = await service.getAuthorizationConditions();
      expect(conditions2).toEqual(conditions1);

      // Clean up
      await testData.cleanup();
    });

    it("should cache filter conditions", async () => {
      const testData = await createTestData();

      const service = new InsightsBookingService({
        prisma,
        options: {
          scope: "user",
          userId: testData.user.id,
          orgId: testData.org.id,
        },
        filters: {
          eventTypeId: testData.eventType.id,
        },
      });

      // First call should build conditions
      const conditions1 = await service.getFilterConditions();
      expect(conditions1).toEqual({
        AND: [
          {
            OR: [{ eventTypeId: testData.eventType.id }, { eventParentId: testData.eventType.id }],
          },
        ],
      });

      // Second call should use cached conditions
      const conditions2 = await service.getFilterConditions();
      expect(conditions2).toEqual(conditions1);

      await testData.cleanup();
    });
  });

  describe("findMany", () => {
    it("should combine authorization and filter conditions", async () => {
      const testData = await createTestData({
        teamRole: MembershipRole.OWNER,
        },
      });

      const results = await service.findMany({
        select: {
          id: true,
          title: true,
        },
      });

      // Should return the user booking since it matches both conditions
      expect(results).toHaveLength(1);
      expect(results[0]?.id).toBe(userBooking.id);

      // Clean up
      await prisma.booking.delete({