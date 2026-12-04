# Jenkins и все файлы CI/CD — ветка jenkins

Эта ветка содержит всё, что Jenkins получает из Git: pipeline, код приложения,
тесты и Ansible. Ветка `lab_5` используется только локально для запуска Nexus,
app-host и PostgreSQL, а также для материалов сдачи. Jenkins её не скачивает,
поэтому новые изменения `lab_5` можно отправить в конце работы.

```text
Jenkinsfile.build        проверки, сборка архива и публикация в Nexus
Jenkinsfile.deploy       скачивание архива и вызов Ansible
app.py                  Flask-приложение из Лабы №2
requirements.txt        зависимости приложения
requirements-dev.txt    pytest, Allure и Ruff
tests/ и pytest.ini     unit-тесты и их настройки
ansible/                инструкции установки на app-host
Dockerfile, plugins.txt образ Jenkins с нужными инструментами
compose.yaml            запуск самого Jenkins
```

## Запуск стенда

В обычном PowerShell:

```powershell
cd C:\Users\zvere\design_hw
git push origin jenkins
git switch jenkins
docker network create lab5
docker compose up -d --build
git switch lab_5
docker compose up -d --build
```

Сеть создаётся один раз; если она уже существует, пропустить ошибку.
В локальной ветке `lab_5` предварительно создать `.env` из `.env.example`
и задать пароли (существующий файл не перезаписывать).
Отправлять ветку `lab_5` в GitHub для работы pipeline не требуется.
Изменения приложения, тестов, Ansible и Jenkinsfile нужно коммитить и отправлять
именно из ветки `jenkins`.

Обе Compose-конфигурации используют сеть `lab5`, но разные имена проектов.
Переключение локальной ветки не останавливает запущенные контейнеры.
Нужны Docker Desktop с Linux containers, интернет и желательно от 6 ГБ памяти Docker.
Jenkins: http://localhost:8090, Nexus: http://localhost:8081,
приложение после деплоя: http://localhost:8082.

## Настройка Jenkins

В ветке `jenkins` получить начальный пароль:

```powershell
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Пройти мастер первого входа. Плагины уже перечислены в `plugins.txt`.
В **Manage Jenkins → Tools → Allure Commandline installations** добавить:
Name `allure2`, Home `/opt/allure`, автоматическую установку выключить.

Настроить raw-репозиторий Nexus `lab-app` по README локальной ветки `lab_5`.
В Jenkins создать credentials типа **Username with password**:

| ID | Username | Password |
|---|---|---|
| nexus_cred | admin | Пароль Nexus после первого входа |
| deploy-ssh | deploy | DEPLOY_PASSWORD из локального .env |

Создать две job типа **Pipeline**, Definition **Pipeline script from SCM**, SCM **Git**:

| Поле | Job lab5-build | Job lab5-deploy |
|---|---|---|
| Repository URL | https://github.com/pashazvrv/design_hw.git | Тот же |
| Branch Specifier | */jenkins | */jenkins |
| Script Path | Jenkinsfile.build | Jenkinsfile.deploy |

У deploy job сразу добавить **String Parameter** `VERSION` со значением `1`.
Создать deploy job раньше первого запуска build job.
Для публичного GitHub credentials не нужны; для приватного выбрать их в настройках SCM.

## Как выполняются jobs

Обе job выполняют `checkout scm`: получают **только ветку jenkins**, указанную в UI.
Build job запускает Ruff и pytest, публикует JUnit/Allure, создаёт архив app.py
и requirements.txt, отправляет его в Nexus: `<номер сборки>/app.tar.gz`.
При ошибке анализа или тестов публикация и запуск деплоя не выполняются.

После публикации build job ставит `lab5-deploy` в очередь с параметром VERSION.
Deploy job скачивает архив и запускает Ansible из этой же ветки `jenkins`.
Ansible по SSH устанавливает приложение на app-host и проверяет /health и /.
Зависимости приложения скачиваются с PyPI. Отдельная ветка с исходниками не нужна.
Build не ждёт деплоя (`wait: false`), поэтому смотреть результат обеих jobs.

Нажать **Build Now** у `lab5-build`. Для ручного повторного деплоя:
**lab5-deploy → Build with Parameters → VERSION**, указать номер сборки из Nexus.
Проверка с компьютера: `curl.exe -f http://localhost:8082/health` и
`curl.exe -f http://localhost:8082/` — ожидается ok и растущий Visits: N.

## Локальная проверка

Установить requirements.txt и requirements-dev.txt в Python virtualenv,
выполнить `pytest` и `ruff check app.py tests`. Четыре unit-теста прошли,
Allure results и JUnit сформированы, Ruff и оба Compose-файла проверены.
Полный Jenkins/Nexus/SSH-деплой пока не подтверждён: агенту недоступен Docker API.

Остановка Jenkins: из этой ветки `docker compose stop`.
Остальной стенд останавливается отдельной командой из локальной ветки `lab_5`.
