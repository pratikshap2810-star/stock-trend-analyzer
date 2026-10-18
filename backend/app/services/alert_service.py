"""
Sends email alerts via SendGrid when a prediction's percent change
crosses a user-configured threshold.

If SENDGRID_API_KEY isn't set (e.g. while developing), send_email()
logs the message instead of sending it, so the rest of the app still
works without a real API key.
"""
from app.config import SENDGRID_API_KEY, ALERT_FROM_EMAIL


def send_email(to_email: str, subject: str, body: str) -> bool:
    if not SENDGRID_API_KEY:
        print(f"[DEV MODE - no SENDGRID_API_KEY set] Would email {to_email}: "
              f"{subject}\n{body}")
        return True

    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail

        message = Mail(
            from_email=ALERT_FROM_EMAIL,
            to_emails=to_email,
            subject=subject,
            plain_text_content=body,
        )
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        return 200 <= response.status_code < 300
    except Exception as e:
        print(f"Email send failed: {e}")
        return False


def build_alert_message(ticker: str, predicted_close: float, last_close: float,
                         pct_change: float, trend: str) -> tuple[str, str]:
    subject = f"📈 Stock Alert: {ticker} predicted to move {pct_change:+.2f}%"
    body = (
        f"Alert for {ticker}\n\n"
        f"Last actual close: {last_close:.2f}\n"
        f"Predicted next close: {predicted_close:.2f}\n"
        f"Predicted change: {pct_change:+.2f}% ({trend})\n\n"
        f"This is an automated prediction from your LSTM model, "
        f"not financial advice."
    )
    return subject, body


def check_and_send_alerts(db, ticker: str, predicted_close: float,
                           last_close: float, pct_change: float, trend: str):
    """
    Looks up active AlertRules for this ticker whose threshold is
    crossed by the current prediction, sends emails, and logs results.
    """
    from app.models.alert import AlertRule, AlertLog

    rules = (
        db.query(AlertRule)
        .filter(AlertRule.ticker == ticker, AlertRule.active == True)  # noqa: E712
        .all()
    )

    sent = []
    for rule in rules:
        if abs(pct_change) >= rule.threshold_percent:
            subject, body = build_alert_message(ticker, predicted_close, last_close, pct_change, trend)
            success = send_email(rule.email, subject, body)
            log = AlertLog(
                rule_id=rule.id,
                ticker=ticker,
                message=subject,
                success=success,
            )
            db.add(log)
            sent.append({"email": rule.email, "success": success})

    db.commit()
    return sent
