#!/usr/bin/env python3

import json
import smtplib
import logging
import time
from email.mime.text import MIMEText
from datetime import datetime
import sys


def setup_logging(cfg):
    level = getattr(logging, cfg.get("level", "INFO"))

    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(cfg["file"]),
            logging.StreamHandler(sys.stdout)
        ]
    )


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_nth_weekday(today, weekday, n):
    count = 0
    for day in range(1, today.day + 1):
        if datetime(today.year, today.month, day).weekday() == weekday:
            count += 1
    return count == n


def build_html():
    return """
    <html>
    <body style="margin:0;padding:0;background-color:#f4f6f8;font-family:Arial,sans-serif;">
        <div style="max-width:600px;margin:40px auto;background:#ffffff;border-radius:8px;padding:24px;">
            
            <h2 style="color:#2c3e50;margin-bottom:16px;">
                Уведомление о необходимости заполнения табеля
            </h2>

            <p style="font-size:14px;color:#333;">
                Уважаемые коллеги,
            </p>

            <p style="font-size:14px;color:#333;">
                Просим вас заполнить табель в установленном порядке.
            </p>

            <p style="font-size:14px;color:#333;">
                Заполнение табеля является обязательной процедурой и необходимо для корректного ведения внутренней отчетности.
            </p>

            <div style="margin:20px 0;padding:12px;background:#eef6ff;border-left:4px solid #3498db;">
                Просим выполнить данное действие в ближайшее время.
            </div>

            <p style="font-size:14px;color:#333;">
                Если табель уже заполнен, дополнительных действий не требуется.
            </p>

            <hr style="margin:24px 0;border:none;border-top:1px solid #ddd;">

            <p style="font-size:12px;color:#777;">
                Данное письмо сформировано автоматически. Пожалуйста, не отвечайте на него.
            </p>

        </div>
    </body>
    </html>
    """


def send_email_with_retry(config):
    smtp_cfg = config["smtp"]
    email_cfg = config["email"]
    retry_cfg = config["retry"]

    msg = MIMEText(build_html(), "html", "utf-8")
    msg["Subject"] = email_cfg["subject"]
    msg["From"] = email_cfg["from"]
    msg["To"] = ", ".join(email_cfg["recipients"])

    attempts = retry_cfg.get("attempts", 3)
    delay = retry_cfg.get("delay_seconds", 60)

    for attempt in range(1, attempts + 1):
        try:
            logging.info(f"Попытка отправки #{attempt}")

            with smtplib.SMTP(smtp_cfg["host"], smtp_cfg["port"]) as server:
                server.starttls()
                server.login(smtp_cfg["username"], smtp_cfg["password"])
                server.sendmail(
                    email_cfg["from"],
                    email_cfg["recipients"],
                    msg.as_string()
                )

            logging.info("Письмо успешно отправлено")
            return True

        except Exception as e:
            logging.error(f"Ошибка SMTP: {e}")

            if attempt < attempts:
                logging.info(f"Повтор через {delay} сек...")
                time.sleep(delay)
            else:
                logging.error("Все попытки отправки исчерпаны")
                return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 main.py config.json")
        sys.exit(1)

    config = load_config(sys.argv[1])
    setup_logging(config["logging"])

    today = datetime.now()
    weekday = config["schedule"]["weekday"]
    nth = config["schedule"]["nth"]

    logging.info(f"Проверка даты: weekday={weekday}, nth={nth}")

    if is_nth_weekday(today, weekday, nth):
        logging.info("Условие выполнено — отправка письма")
        send_email_with_retry(config)
    else:
        logging.info("Условие не выполнено — пропуск")


if __name__ == "__main__":
    main()