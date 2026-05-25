import React from "react";

import AppListCard from "@calcom/features/apps/components/AppListCard";
import DisconnectIntegration from "@calcom/features/apps/components/DisconnectIntegration";
import AdditionalCalendarSelector from "@calcom/features/calendars/AdditionalCalendarSelector";
import { CalendarSwitch } from "@calcom/features/calendars/CalendarSwitch";
import { useLocale } from "@calcom/lib/hooks/useLocale";
              description={connectedCalendar.primary?.email ?? connectedCalendar.integration.description}
              className="border-subtle mt-4 rounded-lg border"
              actions={
                // Delegation credential can't be disconnected
                !connectedCalendar.delegationCredentialId &&
                !disableConnectionModification && (
                  <div className="flex w-32 justify-end">
                    <DisconnectIntegration
                      credentialId={connectedCalendar.credentialId}
                      trashIcon
                      onSuccess={onChanged}
                      buttonProps={{ className: "border border-default" }}
                    />
                  </div>
                )
              }>
              <div className="border-subtle border-t">
                {!fromOnboarding && (
                          destination={cal.externalId === destinationCalendarId}
                          credentialId={cal.credentialId}
                          eventTypeId={shouldUseEventTypeScope ? eventTypeId : null}
                          delegationCredentialId={connectedCalendar.delegationCredentialId}
                        />
                      ))}
                    </ul>
            }
            iconClassName="h-10 w-10 ml-2 mr-1 mt-0.5"
            actions={
              // Delegation credential can't be disconnected
              !connectedCalendar.delegationCredentialId && (
                <div className="flex w-32 justify-end">
                  <DisconnectIntegration
                    credentialId={connectedCalendar.credentialId}
                    trashIcon
                    onSuccess={onChanged}
                    buttonProps={{ className: "border border-default" }}
                  />
                </div>
              )
            }
          />
        );
      refetchOnWindowFocus: false,
    }
  );
  const { isPending } = props;
  const showScopeSelector = !!props.eventTypeId;
  const isDisabled = disabledScope ? disabledScope === scope : false;