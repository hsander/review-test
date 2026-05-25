    });
  },

  async disable(password: string, code: string) {
    return fetch("/api/auth/two-factor/totp/disable", {
      method: "POST",
      body: JSON.stringify({ password, code }),
      headers: {
        "Content-Type": "application/json",
      },