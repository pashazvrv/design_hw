# Лаба 5. Локальный стенд и материалы сдачи
Приложение взято из лабы 2. Его код, тесты, Ansible и Jenkinsfile находятся
в ветке `jenkins`.

```text
host/                   Linux-хост с Python, SSH и Supervisor
jenkins/                Dockerfile и плагины контейнера Jenkins
compose.yaml            весь стенд: Jenkins, Nexus, app-host, PostgreSQL
.env.example            образец локальных паролей
images/                 скриншоты стенда и запусков Jenkins
```

## Запуск

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose ps
```


Jenkins: http://localhost:8090. Nexus: http://localhost:8081.
Приложение: http://localhost:8082 после успешной deploy job.


```powershell
docker compose ps -a
docker compose logs --tail=60 jenkins
```

![alt text](images/01-compose-first-attempt.png)

## Jenkins

Открыть http://localhost:8090. Начальный пароль:

```powershell
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

![alt text](images/02-jenkins-first-start.png)

Обновили пароль в Jenkins

## Nexus


```powershell
docker compose exec nexus cat /nexus-data/admin.password
```




### Создание хранилища для архивов приложения

![alt text](images/03-nexus-repository.png)



```sh
cd ansible
ansible-playbook -i inventory.ini deploy.yml
```

В inventory указан app-host. Плейбук получает SSH_USER и SSH_PASSWORD из credentials
`deploy-ssh`, переносит архив на хост, устанавливает зависимости в virtualenv,
перезапускает Gunicorn через Supervisor и проверяет /health и /.
Зависимости скачиваются с PyPI. При ручном повторном деплое используется текущий
Ansible из ветки jenkins; автоматического отката приложения и БД нет.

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
из текущей ветки `lab_5` выполнить `docker compose exec jenkins ssh-keygen -R app-host`,
затем повторить deploy. Пароль базы из .env применяется при первоначальном создании БД;
его изменение не обновляет пароль в существующей базе автоматически.

## Локальные проверки и остановка

Для локальной проверки кода переключиться на ветку `jenkins`, установить
requirements.txt и requirements-dev.txt в Python virtualenv, выполнить
`pytest` и `ruff check app.py tests`, затем вернуться в `lab_5`. Локально четыре теста прошли, отчёты
JUnit/Allure сформированы, Ruff прошёл. Обновлённый общий Compose проверен через
`docker compose config --quiet`. Архив содержит
app.py и requirements.txt. Полный Docker/Jenkins/Nexus/Ansible-запуск ещё не подтверждён:
агенту недоступен Docker API. Скриншоты сдачи добавить после реального запуска.

`docker compose stop` останавливает весь стенд, включая Jenkins.
`docker compose up -d` запускает его снова.
`docker compose down` удаляет эти контейнеры, сохраняя данные. Явно именованные
volume `lab5_jenkins-data`, `lab5_nexus-data` и `lab5_pgdata` совместимы с предыдущим стендом.
**`docker compose down -v` удалит настройки Jenkins и данные Nexus и PostgreSQL.**

## Скриншоты работы Jenkins

Репозиторий Nexus после настройки:

![Репозиторий lab-app в Nexus](images/04-nexus-repository-current.png)

Задания Jenkins после первого неуспешного запуска:

![Задания Jenkins](images/05-jenkins-jobs.png)
местами облачно

Сборка №4: все этапы сборочной job завершились успешно.
Результат отдельной deploy job этим скриншотом не подтверждается.

![Успешная сборка lab5-build](images/06-build-success.png)
москва не сразу строилась
