# Руководство по развертыванию на сервере

Это руководство поможет вам развернуть Telegram Online Status Monitor на сервере.

## Предварительные требования

- Сервер с Linux (Ubuntu/Debian рекомендуется)
- Python 3.8+ (для systemd метода) или Docker (для Docker метода)
- Доступ к серверу по SSH
- Настроенные Telegram API credentials

## Подготовка

### 1. Клонирование проекта на сервер

```bash
# Если проект еще не на сервере
git clone <repository-url>
cd OnlineCheck
```

### 2. Настройка переменных окружения

```bash
# Создание .env файла из примера
cp env.example .env

# Редактирование .env файла
nano .env
```

Заполните следующие обязательные переменные:
- `TELEGRAM_API_ID` - ваш API ID из https://my.telegram.org/apps
- `TELEGRAM_API_HASH` - ваш API Hash
- `TELEGRAM_SESSION_STRING` - строка сессии Telethon (см. ниже)
- `TELEGRAM_BOT_TOKEN` - токен бота от @BotFather
- `TELEGRAM_CHAT_ID` - ваш Telegram ID или ID группы
- `TARGET_USER_ID` - ID или username пользователя для отслеживания

### 3. Генерация сессии Telethon

На сервере или локально:

```bash
python3 generate_session.py
```

Скопируйте выведенную строку сессии в `.env` как `TELEGRAM_SESSION_STRING`.

## Методы развертывания

### Метод 1: Docker (Рекомендуется)

**Преимущества:**
- Изоляция окружения
- Простое управление
- Автоматический перезапуск

**Требования:**
- Docker
- Docker Compose

**Установка Docker (если не установлен):**

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Установка Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

**Развертывание:**

```bash
# Использование скрипта развертывания
./deploy.sh docker

# Или вручную
docker-compose up -d --build
```

**Управление:**

```bash
# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down

# Перезапуск
docker-compose restart

# Обновление (после git pull)
docker-compose up -d --build
```

### Метод 2: Systemd (Сервис Linux)

**Преимущества:**
- Нативная интеграция с системой
- Автозапуск при загрузке
- Управление через systemctl

**Требования:**
- Python 3.8+
- Права root/sudo

**Развертывание:**

```bash
# Использование скрипта развертывания
sudo ./deploy.sh systemd

# Или вручную
# 1. Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
deactivate

# 2. Создание директорий
mkdir -p sessions data

# 3. Обновление путей в onlinechecker.service
# Отредактируйте WorkingDirectory и ExecStart

# 4. Установка сервиса
sudo cp onlinechecker.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable onlinechecker
sudo systemctl start onlinechecker
```

**Управление:**

```bash
# Просмотр статуса
sudo systemctl status onlinechecker

# Просмотр логов
sudo journalctl -u onlinechecker -f

# Перезапуск
sudo systemctl restart onlinechecker

# Остановка
sudo systemctl stop onlinechecker

# Запуск
sudo systemctl start onlinechecker
```

## Проверка работы

После развертывания проверьте:

1. **Логи приложения:**
   ```bash
   # Docker
   docker-compose logs -f
   
   # Systemd
   sudo journalctl -u telegram-online-monitor -f
   ```

2. **Отправьте команду боту:**
   - Найдите вашего бота в Telegram
   - Отправьте `/start`
   - Должно прийти сообщение с кнопками

3. **Проверка статуса:**
   - Нажмите кнопку "📊 Статус" в боте
   - Должен прийти текущий статус отслеживаемого пользователя

## Обновление приложения

### Docker метод:

```bash
# Получение обновлений
git pull

# Пересборка и перезапуск
docker-compose up -d --build
```

### Systemd метод:

```bash
# Получение обновлений
git pull

# Активация виртуального окружения и обновление зависимостей
source venv/bin/activate
pip install -r requirements.txt
deactivate

# Перезапуск сервиса
sudo systemctl restart onlinechecker
```

## Устранение проблем

### Проблема: Контейнер не запускается

```bash
# Проверка логов
docker-compose logs

# Проверка статуса контейнера
docker ps -a
```

### Проблема: Сервис не запускается

```bash
# Проверка статуса
sudo systemctl status onlinechecker

# Проверка логов
sudo journalctl -u onlinechecker -n 50
```

### Проблема: Ошибка авторизации

- Проверьте правильность `TELEGRAM_SESSION_STRING` в `.env`
- Убедитесь, что сессия не истекла
- Пересоздайте сессию с помощью `generate_session.py`

### Проблема: Бот не отвечает

- Проверьте правильность `TELEGRAM_BOT_TOKEN`
- Убедитесь, что бот запущен (отправьте `/start` боту)
- Проверьте `TELEGRAM_CHAT_ID` (должен быть ваш ID или ID группы)

## Безопасность

⚠️ **Важные рекомендации:**

1. **Никогда не коммитьте `.env` файл:**
   ```bash
   # Убедитесь, что .env в .gitignore
   echo ".env" >> .gitignore
   ```

2. **Ограничьте доступ к файлам:**
   ```bash
   chmod 600 .env
   ```

3. **Используйте firewall:**
   ```bash
   # Разрешить только SSH (если нужно)
   sudo ufw allow 22/tcp
   sudo ufw enable
   ```

4. **Регулярные обновления:**
   - Обновляйте систему: `sudo apt update && sudo apt upgrade`
   - Обновляйте зависимости: `pip install --upgrade -r requirements.txt`

## Мониторинг

### Настройка мониторинга логов

Можно настроить автоматическую отправку логов в файл:

```bash
# Docker - логи уже сохраняются
docker-compose logs >> app.log 2>&1

# Systemd - настройка в onlinechecker.service
# StandardOutput=append:/var/log/onlinechecker.log
# StandardError=append:/var/log/onlinechecker.log
```

### Настройка автоматических бэкапов

Создайте скрипт для бэкапа данных:

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf backup_$DATE.tar.gz data/ sessions/ .env
```

Добавьте в crontab для ежедневного бэкапа:
```bash
0 2 * * * /path/to/backup.sh
```

## Дополнительные настройки

### Изменение интервала проверки

Отредактируйте `.env`:
```env
CHECK_INTERVAL=60  # Проверка каждые 60 секунд
```

### Настройка уровня логирования

Отредактируйте `.env`:
```env
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR
```

## Поддержка

При возникновении проблем:
1. Проверьте логи приложения
2. Убедитесь, что все переменные окружения заполнены правильно
3. Проверьте подключение к интернету на сервере
4. Убедитесь, что Telegram API доступен
