import type { App, Attendee, Credential, EventTypeCustomInput, DestinationCalendar } from "@prisma/client";
import { Prisma } from "@prisma/client";
import async from "async";
import { isValidPhoneNumber } from "libphonenumber-js";
) {
  const availableUsers: IsFixedAwareUser[] = [];

  const originalBookingDuration = input.originalRescheduledBooking
    ? dayjs(input.originalRescheduledBooking.endTime).diff(
        dayjs(input.originalRescheduledBooking.startTime),
        "minutes"
      {
        userId: user.id,
        eventTypeId: eventType.id,
        duration: originalBookingDuration,
        ...input,
      },
      {
  if (!eventType) throw new HttpError({ statusCode: 404, message: "eventType.notFound" });

  const isTeamEventType =
    !!eventType.schedulingType && ["COLLECTIVE", "ROUND_ROBIN"].includes(eventType.schedulingType);

  const paymentAppData = getPaymentAppData(eventType);

    throw new HttpError({ statusCode: 400, message: error.message });
  }

  const loadUsers = async () => {
    try {
      if (!eventTypeId) {
        if (!Array.isArray(dynamicUserList) || dynamicUserList.length === 0) {
          throw new Error("dynamicUserList is not properly defined or empty.");
        }

        const users = await prisma.user.findMany({
          where: {
            username: { in: dynamicUserList },
          },
          select: {
            ...userSelect.select,
            credentials: true,
            metadata: true,
          },
        });

        return users;
      } else {
        const hosts = eventType.hosts || [];

        if (!Array.isArray(hosts)) {
          throw new Error("eventType.hosts is not properly defined.");
        }

        const users = hosts.map(({ user, isFixed }) => ({
          ...user,
          isFixed,
        }));

        return users.length ? users : eventType.users;
      }
    } catch (error) {
      if (error instanceof HttpError || error instanceof Prisma.PrismaClientKnownRequestError) {
        throw new HttpError({ statusCode: 400, message: error.message });
      }
      throw new HttpError({ statusCode: 500, message: "Unable to load users" });
    }
  };
  // loadUsers allows type inferring
  let users: (Awaited<ReturnType<typeof loadUsers>>[number] & {
    isFixed?: boolean;
    : getLocationValueForDB(locationBodyString, eventType.locations);

  const customInputs = getCustomInputsResponses(reqBody, eventType.customInputs);
  const teamDestinationCalendars: DestinationCalendar[] = [];

  // Organizer or user owner of this event type it's not listed as a team member.
  const teamMemberPromises = users.slice(1).map(async (user) => {
    // push to teamDestinationCalendars if it's a team event but collective only
    if (isTeamEventType && eventType.schedulingType === "COLLECTIVE" && user.destinationCalendar) {
      teamDestinationCalendars.push(user.destinationCalendar);
    }
    return {
      email: user.email ?? "",
      name: user.name ?? "",
      firstName: "",
      lastName: "",
      timeZone: user.timeZone,
      language: {
        translate: await getTranslation(user.locale ?? "en", "common"),
        locale: user.locale ?? "en",
      },
    };
  });

  const teamMembers = await Promise.all(teamMemberPromises);

    attendees: attendeesList,
    location: bookingLocation, // Will be processed by the EventManager later.
    conferenceCredentialId,
    destinationCalendar: eventType.destinationCalendar
      ? [eventType.destinationCalendar]
      : organizerUser.destinationCalendar
      ? [organizerUser.destinationCalendar]
      : null,
    hideCalendarNotes: eventType.hideCalendarNotes,
    requiresConfirmation: requiresConfirmation ?? false,
    eventTypeId: eventType.id,
    // if seats are not enabled we should default true
    seatsShowAttendees: eventType.seatsPerTimeSlot ? eventType.seatsShowAttendees : true,
    seatsPerTimeSlot: eventType.seatsPerTimeSlot,
    schedulingType: eventType.schedulingType,
  };

  if (isTeamEventType && eventType.schedulingType === "COLLECTIVE") {
    evt.destinationCalendar?.push(...teamDestinationCalendars);
  }

  /* Used for seats bookings to update evt object with video data */
  const addVideoCallDataToEvt = (bookingReferences: BookingReference[]) => {
    const videoCallReference = bookingReferences.find((reference) => reference.type.includes("_video"));
          id: organizerUser.id,
        },
      },
      destinationCalendar:
        evt.destinationCalendar && evt.destinationCalendar.length > 0
          ? {
              connect: { id: evt.destinationCalendar[0].id },
            }
          : undefined,
    };

    if (reqBody.recurringEventId) {