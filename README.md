# ДЗ6. Настройка веб-серверов

**Кулаков Никита Сергеевич, Web-13** · [Условия задания](https://github.com/Highoc/web-tasks/blob/master/homeworks/markdown/task-6.md)

## Запуск

Из корня проекта скопируйте `.env.example` в `.env.docker`, если его ещё нет. Замените заглушки секретов в `.env.docker`, затем запустите:

```powershell
docker compose up -d --build web nginx wsgi-echo
docker compose exec web python manage.py migrate
```

Сайт доступен на [localhost:8000](http://localhost:8000/). Если порт занят, задайте другой через `NGINX_PORT` и используйте его в адресах ниже.

## Что сделано и как проверить

- [Gunicorn](conf/gunicorn.py) запускает Django с двумя воркерами. [nginx](conf/nginx.docker.conf) проксирует запросы к страницам через upstream `web:8000`. Проверка — [форма входа](http://localhost:8000/login/).
- nginx отдаёт статику и `/uploads/` с браузерным кэшем на сутки. Текстовые файлы сжимаются gzip. Проверка — [sample.html](http://localhost:8000/sample.html).
- [Отдельное WSGI-приложение](web-edu/app/wsgi_echo.py) без Django возвращает GET-параметры и поля POST-формы на порту 8081.
- `proxy_cache` хранит успешный ответ `/cache-demo/` одну минуту. Для проверки выберите новое значение `check` и выполните два одинаковых запроса подряд. Первый вернёт `X-Cache-Status: MISS`, второй — `HIT`.

```powershell
curl.exe -i "http://localhost:8081/?tag=web" -d "name=Nikita&name=Alex"
curl.exe -i "http://localhost:8000/cache-demo/?check=1"
curl.exe -i "http://localhost:8000/cache-demo/?check=1"
```

## Нагрузочные замеры

ApacheBench выполнен в сети Docker Compose. В каждом замере 10 000 запросов, до 20 одновременно, размер ответа 46 байт. Перед последним замером кэш прогрет одним запросом.

| Сценарий | Запросов в секунду |
| --- | ---: |
| Статика через nginx | 4 983,94 |
| Та же статика через Gunicorn | 808,19 |
| Динамический ответ напрямую через Gunicorn | 759,89 |
| Динамический ответ через nginx без кэша | 799,71 |
| Динамический ответ через nginx с кэшем | 5 062,22 |

В этом прогоне nginx отдал тот же файл с пропускной способностью **в 6,17 раза** выше, чем Gunicorn. По сравнению с динамическим ответом через Gunicorn разница составила **6,56 раза**. `proxy_cache` увеличил пропускную способность проксируемого маршрута **в 6,33 раза**.

[Команды и полный вывод ApacheBench](benchmarks/task-6-ab.txt).
