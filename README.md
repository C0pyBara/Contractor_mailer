# Mail Scheduler

Скрипт для отправки email по расписанию:
n-ый день недели месяца (например: 2-й вторник).

Возможности

- SMTP отправка
- HTML письмо
- Несколько получателей
- Retry при ошибках
- Логирование
- Конфигурация через JSON


Установка

```bash
git clone https://github.com/C0pyBara/Contractor_mailer
cd mail-scheduler
```

Python

```bash
python3 --version
```

(нужно 3.8+)

---

Настройка

Отредактируйте:

```
config.json
```

---

 Запуск

```bash
python3 main.py config.json
```

---

Cron

Открыть cron:

```bash
crontab -e
```

Добавить:

```bash
0 9 * * * /usr/bin/python3 /path/to/main.py /path/to/config.json
```

---

Как работает

Скрипт запускается каждый день, но отправляет письмо только если сегодня:

- нужный день недели
- нужный порядковый номер в месяце

---

Retry

Настраивается в config:

```json
"retry": {
  "attempts": 3,
  "delay_seconds": 60
}
```

---

Логи

Пишутся в:

```
mail_scheduler.log
```

---

Безопасность

Рекомендуется:

- не хранить пароль в config
- использовать переменные окружения
- или `.env`

---

Пример

2-й вторник месяца:

```json
"weekday": 1,
"nth": 2
```

