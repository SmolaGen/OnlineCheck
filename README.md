# Telegram Online Status Monitor

Приложение для мониторинга онлайн-статуса пользователя Telegram с отправкой уведомлений в Telegram-бота.

## Возможности

- ✅ Авторизация в Telegram через сессию (строка сессии или файл)
- ✅ Периодическая проверка онлайн-статуса пользователя
- ✅ Отправка уведомлений в Telegram-бота с inline-кнопками
- ✅ Определение статуса: онлайн, оффлайн, последний раз онлайн
- ✅ Безопасное хранение данных через переменные окружения
- ✅ Обработка ошибок и логирование
- ✅ Поддержка Docker для легкого развертывания

## Требования

- Python 3.8+
- Telegram API credentials (api_id, api_hash)
- Telegram Bot Token (от @BotFather)
- Telethon сессия (строка или файл)

## Установка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd OnlineCheck
```

### 2. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 3. Получение Telegram API credentials

1. Перейдите на https://my.telegram.org/apps
2. Войдите в свой аккаунт
3. Создайте новое приложение
4. Скопируйте `api_id` и `api_hash`

### 4. Создание Telegram-бота

1. Найдите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен

### 5. Получение сессии Telethon

#### Вариант A: Использование строки сессии (рекомендуется)

Создайте скрипт `generate_session.py`:

```python
from telethon import TelegramClient
from telethon.sessions import StringSession

api_id = YOUR_API_ID
api_hash = 'YOUR_API_HASH'

with TelegramClient(StringSession(), api_id, api_hash) as client:
    print("Сессия сгенерирована:")
    print(client.session.save())
```

Запустите скрипт и скопируйте выведенную строку сессии.

#### Вариант B: Использование файла сессии

При первом запуске приложения Telethon автоматически создаст файл сессии после авторизации.

### 6. Настройка переменных окружения

Скопируйте `env.example` в `.env` и заполните значения:

```bash
cp env.example .env
```

Отредактируйте `.env`:

```env
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_SESSION_STRING=your_session_string
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
TARGET_USER_ID=@username
CHECK_INTERVAL=30
```

**Важно:**
- `TELEGRAM_CHAT_ID` - ваш Telegram ID (можно узнать у [@userinfobot](https://t.me/userinfobot)) или ID группы
- `TARGET_USER_ID` - ID или username пользователя для отслеживания (например: `123456789` или `@username`)
- `CHECK_INTERVAL` - интервал проверки в секундах (по умолчанию 30)

## Быстрый старт

1. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Настройте `.env` файл:**
   ```bash
   cp env.example .env
   # Отредактируйте .env и заполните все необходимые значения
   ```

3. **Сгенерируйте сессию Telethon:**
   ```bash
   python generate_session.py
   # Скопируйте выведенную строку сессии в .env как TELEGRAM_SESSION_STRING
   ```

4. **Запустите приложение:**
   ```bash
   python main.py
   ```

## Использование

### Локальный запуск

```bash
python main.py
```

### Запуск с Docker

1. Убедитесь, что файл `.env` настроен
2. Запустите контейнер:

```bash
docker-compose up -d
```

3. Просмотр логов:

```bash
docker-compose logs -f
```

4. Остановка:

```bash
docker-compose down
```

## Структура проекта

```
OnlineCheck/
├── main.py              # Основной файл приложения
├── requirements.txt     # Зависимости Python
├── Dockerfile          # Docker образ
├── docker-compose.yml  # Docker Compose конфигурация
├── env.example         # Пример переменных окружения
└── README.md           # Документация
```

## Безопасность

⚠️ **Важные рекомендации по безопасности:**

1. **Никогда не коммитьте** файл `.env` в репозиторий
2. Добавьте `.env` в `.gitignore`
3. Храните строку сессии в безопасном месте
4. Не делитесь своими API credentials
5. Используйте переменные окружения вместо хардкода

## Обработка ошибок

Приложение обрабатывает следующие ошибки:

- Пользователь не найден или не в контактах
- Статус пользователя недоступен (приватность)
- Проблемы с подключением к Telegram API
- Ошибки отправки сообщений в бота

Все ошибки логируются в консоль.

## Логирование

Приложение использует стандартный модуль `logging` Python. Уровень логирования можно изменить в `main.py`:

```python
logging.basicConfig(level=logging.DEBUG)  # Для детального логирования
```

## Ограничения

- Для отслеживания статуса пользователь должен быть в ваших контактах или вы должны быть в общем чате
- Некоторые пользователи могут скрыть свой статус в настройках приватности
- Telegram API имеет ограничения на частоту запросов (rate limiting)

## Устранение неполадок

### Проблема: "Клиент не авторизован"

**Решение:** Проверьте правильность строки сессии или пересоздайте сессию.

### Проблема: "Пользователь не найден"

**Решение:** 
- Убедитесь, что пользователь добавлен в контакты
- Проверьте правильность ID или username
- Убедитесь, что вы и целевой пользователь состоите в общем чате

### Проблема: "Не удалось проверить доступность чата"

**Решение:**
- Убедитесь, что бот добавлен в группу (если используете группу)
- Начните диалог с ботом, отправив ему команду `/start`

## Лицензия

MIT License

## Автор

Создано для мониторинга онлайн-статуса пользователей Telegram.

## Благодарности

- [Telethon](https://github.com/LonamiWebs/Telethon) - библиотека для работы с Telegram API
- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - библиотека для создания Telegram ботов

