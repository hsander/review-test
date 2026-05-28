  }

  async createEvent(event: CalendarEvent): Promise<NewCalendarEventType> {
    const [mainHostDestinationCalendar] = event.destinationCalendar ?? [];
    try {
      const eventsUrl = mainHostDestinationCalendar?.externalId
        ? `/me/calendars/${mainHostDestinationCalendar?.externalId}/events`
        : "/me/calendar/events";

      const response = await this.fetcher(eventsUrl, {