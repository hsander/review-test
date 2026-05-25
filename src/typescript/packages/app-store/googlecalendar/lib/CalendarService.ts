    };
  };

  async createEvent(calEventRaw: CalendarEvent): Promise<NewCalendarEventType> {
    const eventAttendees = calEventRaw.attendees.map(({ id: _id, ...rest }) => ({
      ...rest,
      responseStatus: "accepted",
        responseStatus: "accepted",
      })) || [];
    return new Promise(async (resolve, reject) => {
      const myGoogleAuth = await this.auth.getToken();
      const payload: calendar_v3.Schema$Event = {
        summary: calEventRaw.title,
            id: String(calEventRaw.organizer.id),
            responseStatus: "accepted",
            organizer: true,
            email: calEventRaw.destinationCalendar?.externalId
              ? calEventRaw.destinationCalendar.externalId
              : calEventRaw.organizer.email,
          },
          ...eventAttendees,
      const calendar = google.calendar({
        version: "v3",
      });
      const selectedCalendar = calEventRaw.destinationCalendar?.externalId
        ? calEventRaw.destinationCalendar.externalId
        : "primary";
      calendar.events.insert(
        {
          auth: myGoogleAuth,
          calendarId: selectedCalendar,
          requestBody: payload,
          conferenceDataVersion: 1,
          sendUpdates: "none",

  async updateEvent(uid: string, event: CalendarEvent, externalCalendarId: string): Promise<any> {
    return new Promise(async (resolve, reject) => {
      const myGoogleAuth = await this.auth.getToken();
      const eventAttendees = event.attendees.map(({ ...rest }) => ({
        ...rest,
            id: String(event.organizer.id),
            organizer: true,
            responseStatus: "accepted",
            email: event.destinationCalendar?.externalId
              ? event.destinationCalendar.externalId
              : event.organizer.email,
          },
          ...(eventAttendees as any),

      const selectedCalendar = externalCalendarId
        ? externalCalendarId
        : event.destinationCalendar?.externalId;

      calendar.events.update(
        {
      });

      const defaultCalendarId = "primary";
      const calendarId = externalCalendarId ? externalCalendarId : event.destinationCalendar?.externalId;

      calendar.events.delete(
        {