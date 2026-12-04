# Jenkins — ветка jenkins

В этой ветке только Jenkins: Dockerfile, plugins.txt, compose.yaml и два Jenkinsfile.
Приложение, тесты, Ansible, Nexus и хост приложения находятся в ветке `lab_5`
этого же репозитория. Все файлы лежат в корне своих веток.

## Как связаны ветки

```text
Настройка job: ветка jenkins → Jenkinsfile.build / Jenkinsfile.deploy
                                           ↓ явный git checkout
                                   ветка lab_5: приложение и Ansible
```

В настройках обеих jobs выбирается ветка `*/jenkins`. Внутри Jenkinsfile команда
`git branch: 'lab_5', url: env.APP_REPOSITORY` отдельно скачивает приложение.
Здесь нельзя заменить её на `checkout scm`: он скачал бы ветку Jenkins.

## Запуск локального стенда

Сначала обе ветки должны быть закоммичены и отправлены в GitHub:

```powershell
cd C:\Users\zvere\design_hw
git push origin jenkins lab_5
git switch jenkins
```

Если запущен старый объединённый стенд проекта `lab5`, остановить его без удаления
volume: `docker compose -p lab5 down --remove-orphans`.
Новые Compose-проекты используют прежние имена volume, поэтому настройки Jenkins,
Nexus и данные PostgreSQL сохраняются, если эти volume уже существуют.

Создать общую сеть один раз (если уже существует, пропустить ошибку):

```powershell
docker network create lab5
docker compose up -d --build
git switch lab_5
Copy-Item .env.example .env
```

В `.env` заменить пароли. Если файл уже есть, не перезаписывать его.
Затем, оставаясь в ветке `lab_5`:

```powershell
docker compose up -d --build
```

Контейнер Jenkins продолжает работать при переключении локальной ветки:
исходники Windows к нему не примонтированы. Обе Compose-конфигурации используют
общую внешнюю сеть `lab5` и разные имена проектов.
Нужны Docker Desktop с Linux containers, интернет и желательно от 6 ГБ памяти Docker.

## Настройка Jenkins

Открыть http://localhost:8090. В ветке `jenkins` получить начальный пароль:

```powershell
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Пройти мастер и создать администратора. Плагины уже перечислены в `plugins.txt`.
В **Manage Jenkins → Tools → Allure Commandline installations** добавить:
Name `allure2`, Home `/opt/allure`, автоматическую установку выключить.

Сначала настроить Nexus по README ветки `lab_5`. Затем в Jenkins создать две
credentials типа **Username with password**:

| ID | Username | Password |
|---|---|---|
| nexus_cred | admin | Новый пароль Nexus |
| deploy-ssh | deploy | DEPLOY_PASSWORD из .env ветки lab_5 |

Создать две job типа **Pipeline**, Definition **Pipeline script from SCM**, SCM **Git**:

| Поле | Job lab5-build | Job lab5-deploy |
|---|---|---|
| Repository URL | https://github.com/pashazvrv/design_hw.git | Тот же |
| Branch Specifier | */jenkins | */jenkins |
| Script Path | Jenkinsfile.build | Jenkinsfile.deploy |

У deploy job сразу добавить **String Parameter** `VERSION` со значением по умолчанию `1`.
Создать deploy job раньше первого запуска build job. Для публичного GitHub credentials
не нужны. Для приватного репозитория добавить GitHub credentials также в явный шаг
`git` обоих Jenkinsfile через `credentialsId`.
Если jobs уже настроены, изменить ветку, Script Path и оставить только параметр VERSION.

Нажать **Build Now** у `lab5-build`. Она проверит приложение, загрузит
`<номер сборки>/app.tar.gz` в Nexus и поставит `lab5-deploy` в очередь с `VERSION`.
`wait: false`: build не ждёт деплоя, поэтому проверять успех обеих jobs.
Сбой Ruff или pytest останавливает публикацию и деплой. В build доступны JUnit и Allure.

## Проверка и остановка

Локально проверены тесты приложения, Ruff, оба Compose-файла и упаковка архива.
Полный pipeline, Nexus и SSH-деплой ещё не запускались агентом: Docker API блокируется
песочницей. Реальные скриншоты успешных jobs предстоит получить на рабочем стенде.

Остановить Jenkins: в ветке `jenkins` выполнить `docker compose stop`.
Приложение/Nexus/БД останавливаются отдельной командой из ветки `lab_5`.
