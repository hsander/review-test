        const bookingRefsFiltered: BookingReference[] = bookingToReschedule.references.filter(
          (ref) => !!credentialsMap.get(ref.type)
        );
        bookingRefsFiltered.forEach((bookingRef) => {
          if (bookingRef.uid) {
            if (bookingRef.type.endsWith("_calendar")) {
              const calendar = getCalendar(credentialsMap.get(bookingRef.type));

              return calendar?.deleteEvent(
                bookingRef.uid,
            }

            // Posible to refactor TODO:
            const paymentApp = appStore[paymentAppCredential?.app?.dirName as keyof typeof appStore];
            if (!(paymentApp && "lib" in paymentApp && "PaymentService" in paymentApp.lib)) {
              console.warn(`payment App service of type ${paymentApp} is not implemented`);
              return null;