  }
};

export const deleteScheduledEmailReminder = async (referenceId: string) => {
  try {
    await client.request({
      url: "/v3/user/scheduled_sends",
      method: "POST",
      body: {
        batch_id: referenceId,
        status: "cancel",
      },
    });

    await client.request({
      url: `/v3/user/scheduled_sends/${referenceId}`,
      method: "DELETE",
    });
  } catch (error) {
    console.log(`Error canceling reminder with error ${error}`);