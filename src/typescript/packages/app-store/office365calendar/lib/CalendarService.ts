  }

  async createEvent(event: CalendarEvent): Promise<NewCalendarEventType> {
    try {
      const eventsUrl = event.destinationCalendar?.externalId
        ? `/me/calendars/${event.destinationCalendar?.externalId}/events`
        : "/me/calendar/events";

      const response = await this.fetcher(eventsUrl, {