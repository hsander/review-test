    };
  };

  async createEvent(calEventRaw: CalendarEvent, credentialId: number): Promise<NewCalendarEventType> {
    const eventAttendees = calEventRaw.attendees.map(({ id: _id, ...rest }) => ({
      ...rest,
      responseStatus: "accepted",
        responseStatus: "accepted",
      })) || [];
    return new Promise(async (resolve, reject) => {
      const [mainHostDestinationCalendar] =
        calEventRaw?.destinationCalendar && calEventRaw?.destinationCalendar.length > 0
          ? calEventRaw.destinationCalendar
          : [];
      const myGoogleAuth = await this.auth.getToken();
      const payload: calendar_v3.Schema$Event = {
        summary: calEventRaw.title,
            id: String(calEventRaw.organizer.id),
            responseStatus: "accepted",
            organizer: true,
            email: mainHostDestinationCalendar?.externalId
              ? mainHostDestinationCalendar.externalId
              : calEventRaw.organizer.email,
          },
          ...eventAttendees,
      const calendar = google.calendar({
        version: "v3",
      });
      // Find in calEventRaw.destinationCalendar the one with the same credentialId

      const selectedCalendar = calEventRaw.destinationCalendar?.find(
        (cal) => cal.credentialId === credentialId
      )?.externalId;

      calendar.events.insert(
        {
          auth: myGoogleAuth,
          calendarId: selectedCalendar || "primary",
          requestBody: payload,
          conferenceDataVersion: 1,
          sendUpdates: "none",

  async updateEvent(uid: string, event: CalendarEvent, externalCalendarId: string): Promise<any> {
    return new Promise(async (resolve, reject) => {
      const [mainHostDestinationCalendar] =
        event?.destinationCalendar && event?.destinationCalendar.length > 0 ? event.destinationCalendar : [];
      const myGoogleAuth = await this.auth.getToken();
      const eventAttendees = event.attendees.map(({ ...rest }) => ({
        ...rest,
            id: String(event.organizer.id),
            organizer: true,
            responseStatus: "accepted",
            email: mainHostDestinationCalendar?.externalId
              ? mainHostDestinationCalendar.externalId
              : event.organizer.email,
          },
          ...(eventAttendees as any),

      const selectedCalendar = externalCalendarId
        ? externalCalendarId
        : event.destinationCalendar?.find((cal) => cal.externalId === externalCalendarId)?.externalId;

      calendar.events.update(
        {
      });

      const defaultCalendarId = "primary";
      const calendarId = externalCalendarId
        ? externalCalendarId
        : event.destinationCalendar?.find((cal) => cal.externalId === externalCalendarId)?.externalId;

      calendar.events.delete(
        {