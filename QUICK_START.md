# Быстрый старт - Развертывание на сервере

## 🚀 Быстрое развертывание (5 минут)

### Шаг 1: Подготовка на сервере

```bash
# Подключитесь к серверу по SSH
ssh user@your-server

# Перейдите в директорию проекта
cd OnlineCheck
```

### Шаг 2: Настройка переменных окружения

```bash
# Создайте .env файл
cp env.example .env
nano .env
```

Заполните обязательные поля:
- `TELEGRAM_API_ID` и `TELEGRAM_API_HASH` - получите на https://my.telegram.org/apps
- `TELEGRAM_SESSION_STRING` - сгенерируйте командой: `python3 generate_session.py`
- `TELEGRAM_BOT_TOKEN` - получите у @BotFather в Telegram
- `TELEGRAM_CHAT_ID` - ваш Telegram ID (узнайте у @userinfobot)
- `TARGET_USER_ID` - username или ID пользователя для отслеживания (например: `@username`)

### Шаг 3: Развертывание

**Вариант A: Docker (рекомендуется)**

```bash
./deploy.sh docker
```

**Вариант B: Systemd**

```bash
sudo ./deploy.sh systemd
```

### Шаг 4: Проверка

```bash
# Docker
docker-compose logs -f

# Systemd
sudo journalctl -u onlinechecker -f
```

Отправьте `/start` вашему боту в Telegram - должно прийти сообщение с кнопками.

## 📋 Полезные команды

### Docker

```bash
# Логи
docker-compose logs -f

# Перезапуск
docker-compose restart

# Остановка
docker-compose down

# Обновление
git pull && docker-compose up -d --build
```

### Systemd

```bash
# Статус
sudo systemctl status onlinechecker

# Логи
sudo journalctl -u onlinechecker -f

# Перезапуск
sudo systemctl restart onlinechecker

# Остановка
sudo systemctl stop onlinechecker
```

## ❓ Проблемы?

1. **Бот не отвечает** → Проверьте `TELEGRAM_BOT_TOKEN` и отправьте `/start` боту
2. **Ошибка авторизации** → Пересоздайте сессию: `python3 generate_session.py`
3. **Пользователь не найден** → Убедитесь, что пользователь в контактах или общем чате

Подробная документация: см. `DEPLOYMENT.md`
