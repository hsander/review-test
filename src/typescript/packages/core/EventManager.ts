              id: oldCalendarEvent.credentialId,
            },
          });
          const calendar = getCalendar(calendarCredential);

          await calendar?.deleteEvent(oldCalendarEvent.uid, event, oldCalendarEvent.externalCalendarId);
        }
      }