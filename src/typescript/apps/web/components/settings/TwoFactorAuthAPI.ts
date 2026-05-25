    });
  },

  async disable(password: string, code: string, backupCode: string) {
    return fetch("/api/auth/two-factor/totp/disable", {
      method: "POST",
      body: JSON.stringify({ password, code, backupCode }),
      headers: {
        "Content-Type": "application/json",
      },