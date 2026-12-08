# Why&What

**Кулаков Никита Сергеевич, Web-13**  
Учебный сайт вопросов и ответов на Django и PostgreSQL.

[VK education](https://education.vk.company/profile/nik.kulakov/) · [Условия ДЗ5](https://github.com/Highoc/web-tasks/blob/master/homeworks/markdown/task-5.md)

## Что сделано

- **Redis + Celery + Beat:** Redis используется для кэша Django, очереди задач и расписания RedBeat. Для них выделены разные Redis DB.
- **Кэширование:** популярные теги за 3 месяца и рейтинг участников по вопросам и ответам за неделю пересчитываются каждые 5 минут. Кэш хранится 10 минут; при его отсутствии данные берутся из БД и сохраняются в Redis.
- **Centrifugo:** новые ответы доставляются через WebSocket. На первой странице обновляются список и пагинация, на остальных показывается уведомление. Публикация выполняется задачей Celery.
- **Email:** при новом ответе отдельная задача Celery отправляет письмо автору вопроса. Для локальной почты используется Maildev.
- **Поиск:** PostgreSQL ищет по заголовку и тексту через SearchVector и GIN-индекс. Поддерживаются начала лексем, выпадающие подсказки, debounce 300 мс, кнопка «Найти» и Enter. Минимальная длина запроса — 3 символа, выдача — до 5 вопросов.

## Запуск

Нужен запущенный Docker. Команды выполняются из корня проекта.

1. Создайте файл настроек:

   ```bash
   cp .env.example .env.docker
   ```

2. В `.env.docker` замените `SECRET_KEY`, `POSTGRES_PASSWORD` и четыре заглушки ключей и пароля `CENTRIFUGO_*` отдельными случайными значениями. Адреса сервисов и номера Redis DB в примере уже настроены для Docker.

3. Соберите и запустите сервисы, примените миграции, включая поисковый индекс:

   ```bash
   docker compose up -d --build
   docker compose exec web python manage.py migrate
   docker compose exec web python manage.py check
   ```

Сервисы: PostgreSQL, Django, nginx, Redis, Celery worker, Celery Beat, Centrifugo и Maildev. Статика собирается автоматически при запуске Django.

- Сайт: http://localhost:8000/
- Письма Maildev: http://localhost:1080/
- WebSocket Centrifugo: ws://localhost:8001/connection/websocket

Для проверки создайте аккаунт на сайте и укажите email. Откройте вопрос в двух окнах: новый ответ должен появиться во втором без перезагрузки, а письмо — в Maildev. Поиск можно проверить по слову из заголовка или текста и по началу слова, например `ema` для `email`.

Повторный запуск и остановка:

```bash
docker compose up -d
docker compose down
```

База данных и загруженные файлы сохраняются в Docker volumes.

Статус и логи:

```bash
docker compose ps
docker compose logs --tail=100 web celery celerybeat centrifugo maildev
```

После изменения CSS или JavaScript обновите статику и перезагрузите страницу через Ctrl+F5:

```bash
docker compose exec web python manage.py collectstatic --noinput
```
