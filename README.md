# Приложение и деплой — ветка lab_5

В этой ветке исходники Flask-приложения из Лабы №2, тесты, Ansible и стенд
Nexus + app-host + PostgreSQL. Файлы Jenkins находятся отдельно в ветке `jenkins`.
Обе ветки одного репозитория; для работы Jenkins обе должны быть отправлены в GitHub.

```text
app.py                  приложение: /health и счётчик посещений /
requirements.txt        Flask, Gunicorn, PostgreSQL-драйвер
requirements-dev.txt    pytest, allure-pytest, Ruff
pytest.ini              настройки поиска тестов
tests/test_app.py       четыре unit-теста
ansible/                установка архива на app-host через SSH
host/                   Linux-хост с Python, SSH и Supervisor
compose.yaml            Nexus, app-host, PostgreSQL
.env.example            образец локальных паролей
```

## Запуск

Сначала запустить Jenkins и создать сеть `lab5` по README ветки `jenkins`.
Затем в обычном PowerShell:

```powershell
cd C:\Users\zvere\design_hw
git switch lab_5
Copy-Item .env.example .env
```

В `.env` задать свои пароли, для простоты из букв и цифр. Если файл уже существует,
не перезаписывать. `DEPLOY_PASSWORD` — пароль SSH-пользователя `deploy`,
`POSTGRES_PASSWORD` — пароль приложения и PostgreSQL. Файл игнорируется Git.

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Nexus: http://localhost:8081. Приложение: http://localhost:8082 после деплоя.
Внутри общей Docker-сети адреса сервисов: `nexus:8081`, `app-host:22`, `db:5432`.
Сервис Jenkins запускается своим Compose из ветки `jenkins`.

## Nexus

Открыть http://localhost:8081 и войти как admin с начальным паролем:

```powershell
docker compose exec nexus cat /nexus-data/admin.password
```

Установить новый пароль. Создать **Settings → Repository → Repositories →
Create repository → raw (hosted)**: Name `lab-app`, Blob store `default`,
Deployment policy `Disable redeploy`. Внести новый пароль в Jenkins credentials
`nexus_cred`. Дождаться Nexus при первом запуске: `docker compose logs nexus`.

## Как происходит деплой

Jenkins читает pipeline из ветки `jenkins`, затем явно скачивает **ветку lab_5**.
Build job запускает Ruff и pytest, проверяет синтаксис Python и создаёт архив
из app.py и requirements.txt. Публикует его в Nexus: `<номер сборки>/app.tar.gz`.
Deploy job скачивает эту версию в `dist/app.tar.gz`, затем запускает:

```sh
cd ansible
ansible-playbook -i inventory.ini deploy.yml
```

В inventory указан app-host. Плейбук получает SSH_USER и SSH_PASSWORD из credentials
`deploy-ssh`, переносит архив на хост, устанавливает зависимости в virtualenv,
перезапускает Gunicorn через Supervisor и проверяет /health и /.
Зависимости скачиваются с PyPI. При ручном повторном деплое используется текущий
Ansible из ветки lab_5; автоматического отката приложения и БД нет.

## Проверка

После успешной deploy job:

```powershell
curl.exe -f http://localhost:8082/health
curl.exe -f http://localhost:8082/
curl.exe -f http://localhost:8082/
```

Ожидается ok и растущий Visits: N. Ansible уже делает один запрос к счётчику.
Проверять надо обе job: build только ставит deploy в очередь и не ждёт завершения.

При пересоздании app-host нужен новый деплой. Если изменился SSH host key:
переключиться в ветку `jenkins`, выполнить `docker compose exec jenkins ssh-keygen -R app-host`,
затем повторить deploy. Пароль базы из .env применяется при первоначальном создании БД;
его изменение не обновляет пароль в существующей базе автоматически.

## Локальные проверки и остановка

В Python virtualenv установить requirements.txt и requirements-dev.txt. Команды:
`pytest`, `ruff check app.py tests`. Локально четыре теста прошли, отчёты
JUnit/Allure сформированы, Ruff и оба Compose-файла проверены. Архив содержит
app.py и requirements.txt. Полный Docker/Jenkins/Nexus/Ansible-запуск ещё не подтверждён:
агенту недоступен Docker API. Скриншоты сдачи добавить после реального запуска.

`docker compose stop` останавливает сервисы этой ветки, Jenkins продолжает работать.
`docker compose down` удаляет эти контейнеры, сохраняя данные. Явно именованные
volume `lab5_nexus-data` и `lab5_pgdata` совместимы с предыдущим стендом.
**`docker compose down -v` удалит данные Nexus и PostgreSQL.**
