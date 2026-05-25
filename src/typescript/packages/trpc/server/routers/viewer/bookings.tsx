  Workflow,
  WorkflowsOnEventTypes,
  WorkflowStep,
  PrismaPromise,
} from "@prisma/client";
import {
  BookingStatus,
          },
        });

        // delete scheduled jobs of cancelled bookings
        cancelScheduledJobs(bookingToReschedule);

        //cancel workflow reminders
        const remindersToDelete: PrismaPromise<Prisma.BatchPayload>[] = [];

        bookingToReschedule.workflowReminders.forEach((reminder) => {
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

        await Promise.all(remindersToDelete);

        const [mainAttendee] = bookingToReschedule.attendees;
        // @NOTE: Should we assume attendees language?
        const tAttendees = await getTranslation(mainAttendee.locale ?? "en", "common");