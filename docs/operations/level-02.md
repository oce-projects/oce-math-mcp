# Level 2: dates and deadlines

[All the levels](README.md). Generated page.

## `date_calc`

### `diff`

Days, months and years between two dates, working days.

Keys: expr, variables (one), order, at (a point)

```json
{"operation": "diff", "params": {"date": "2026-11-23T12:00", "end_date": "2026-11-24T12:00"}}
```

### `now`

Today, current date and time.

Keys: timezone

```json
{"operation": "now", "params": {}}
```

### `age`

Age of a person from the date of birth.

Keys: birth_date, ref_date

```json
{"operation": "age", "params": {"birth_date": "1990-05-15", "ref_date": "2026-11-23"}}
```

### `weekday`

Day of the week of a date.

Keys: date

```json
{"operation": "weekday", "params": {"date": "2026-11-23"}}
```

### `add`

Add days, months or working days to a date, deadline.

Keys: date + years, months, weeks, days, hours, minutes, business_days

```json
{"operation": "add", "params": {"date": "2026-12-23", "days": 3, "business_days": true}}
```

### `resolve_relative`

Date from words like next Monday.

Keys: ref_date, target_weekday, which, nth; or days with business_days

```json
{"operation": "resolve_relative", "params": {"ref_date": "2026-11-23", "target_weekday": "thursday", "which": "this_week", "nth": 1}}
```

### `event_schedule`

Dates of repeated appointments.

Keys: date (local date and time), duration_minutes, reminders_before ("48h", "2d", "3bd", "30m"), timezone

```json
{"operation": "event_schedule", "params": {"date": "2026-03-30T10:00", "reminders_before": ["48h", "2d", "3bd", "30m"]}}
```

### `invoice_due`

Due date of an invoice, payment terms, end of month.

Keys: date (invoice date), dffm_days, business_days

```json
{"operation": "invoice_due", "params": {"date": "2026-01-15", "dffm_days": 30}}
```

### `month_calendar`

Calendar of a month.

Keys: date (2026-12 or a date in the month)

```json
{"operation": "month_calendar", "params": {"date": "2026-12"}}
```

### `holidays`

Public holidays of Italy, Easter.

Keys: date (2027 or a date in the year)

```json
{"operation": "holidays", "params": {"date": "2019"}}
```

### `recurring`

Recurring events, rule of repetition.

Keys: date (first occurrence, with time), days or weeks or months or years (interval, only one different from 0), or target_weekday + month_week (monthly by weekday: 1 = first, -1 = last); count or end_date; timezone

```json
{"operation": "recurring", "params": {"date": "2026-12-01T08:00", "target_weekday": "monday", "month_week": 1, "end_date": "2027-02-28"}}
```

### `convert_tz`

Convert a time between time zones.

Keys: date (date and time in timezone), to_timezone

```json
{"operation": "convert_tz", "params": {"date": "2026-11-24T15:00", "to_timezone": "America/New_York"}}
```
