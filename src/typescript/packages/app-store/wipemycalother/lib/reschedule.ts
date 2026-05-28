      (ref) => !!credentialsMap.get(ref.type)
    );
    try {
      bookingRefsFiltered.forEach(async (bookingRef) => {
        if (bookingRef.uid) {
          if (bookingRef.type.endsWith("_calendar")) {
            const calendar = await getCalendar(credentialsMap.get(bookingRef.type));
            return calendar?.deleteEvent(bookingRef.uid, builder.calendarEvent);
          } else if (bookingRef.type.endsWith("_video")) {
            return deleteMeeting(credentialsMap.get(bookingRef.type), bookingRef.uid);