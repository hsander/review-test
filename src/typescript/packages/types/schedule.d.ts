  userId?: number | null;
  start: Date;
  end: Date;
  timeZone?: string;
};

export type Schedule = TimeRange[][];