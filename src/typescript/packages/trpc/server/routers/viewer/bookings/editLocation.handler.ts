      recurringEvent: parseRecurringEvent(booking.eventType?.recurringEvent),
      location,
      conferenceCredentialId: details?.credentialId,
      destinationCalendar: booking?.destinationCalendar
        ? [booking?.destinationCalendar]
        : booking?.user?.destinationCalendar
        ? [booking?.user?.destinationCalendar]
        : [],
      seatsPerTimeSlot: booking.eventType?.seatsPerTimeSlot,
      seatsShowAttendees: booking.eventType?.seatsShowAttendees,
    };