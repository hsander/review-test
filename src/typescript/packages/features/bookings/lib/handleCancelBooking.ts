import {
  BookingStatus,
  MembershipRole,
  Prisma,
  PrismaPromise,
  WebhookTriggerEvents,
  WorkflowMethods,
  WorkflowReminder,
    cancelScheduledJobs(booking);
  });

  //Workflows - delete all reminders for bookings
  const remindersToDelete: PrismaPromise<Prisma.BatchPayload>[] = [];
  updatedBookings.forEach((booking) => {
    booking.workflowReminders.forEach((reminder) => {
      if (reminder.scheduled && reminder.referenceId) {
        if (reminder.method === WorkflowMethods.EMAIL) {
          deleteScheduledEmailReminder(reminder.referenceId);
        } else if (reminder.method === WorkflowMethods.SMS) {
          deleteScheduledSMSReminder(reminder.referenceId);
        }
      }
      const reminderToDelete = prisma.workflowReminder.deleteMany({
        where: {
          id: reminder.id,
        },
      });
      remindersToDelete.push(reminderToDelete);
    });
  });

  const prismaPromises: Promise<unknown>[] = [attendeeDeletes, bookingReferenceDeletes].concat(
    remindersToDelete
  );

  await Promise.all(prismaPromises.concat(apiDeletes));
