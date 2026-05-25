
  if (type === "calendar") {
    // The calendar name is stored as name_calendar
    let calendar = calEvent.destinationCalendar
      ? calEvent.destinationCalendar?.integration.split("_")
      : "calendar";

    if (Array.isArray(calendar)) {