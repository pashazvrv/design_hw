# Лаба 4. Запуск приложения в Kubernetes

Перенесено приложение из [PR Лабы №2](https://github.com/pashazvrv/design_hw/pull/2),
коммит `9153d03f13e0ee9132829e0f92db692ff0c58f0d`.
Исходники, зависимости и Dockerfile используются из `lab_2`.

Схема запроса: `curl → nginx:80 → app:8080 → db:5432`.
`GET /health` возвращает `ok`, `GET /` добавляет посещение в PostgreSQL
и возвращает `Visits: N`.

В папке `k8s/` находятся отдельные манифесты: три Deployment и три внутренних Service, ConfigMap
с конфигурацией nginx и PVC `pgdata` на 1 GiB. PostgreSQL запускается в одной
реплике со стратегией Recreate, чтобы при обновлении два экземпляра не работали
с одним каталогом. PVC использует стандартный StorageClass Minikube.
Доступ с компьютера — через port-forward, дополнительные Ingress и Helm не нужны.
Service обеспечивают поиск по именам `app` и `db`. Это не изоляция сетей:
NetworkPolicy в этой учебной конфигурации не используется.

## Требования

Установить Git, Docker, Minikube и kubectl. Docker должен быть запущен
в режиме Linux containers. Нужен доступ к реестрам образов и PyPI.
Команды выполняются из корня репозитория. Примеры подходят для Bash и PowerShell,
кроме отдельно отмеченных команд копирования и curl.

## Запуск

```sh
minikube start -p lab4 --driver=docker --cpus=2 --memory=3072
docker tag pashazvrv/lab-app:1.0.0 lab-app:lab4
minikube -p lab4 image load lab-app:lab4
kubectl --context=lab4 create namespace lab4
```

Используется отдельный профиль `lab4`, чтобы не затронуть другие кластеры.
Готовый локальный образ Лабы №2 загружается в Minikube без пересборки.
Если он уже называется `lab-app:lab4`, команду `docker tag` пропустить.
Если образа нет локально, сначала выполнить `docker pull pashazvrv/lab-app:1.0.0`.
Для сборки из исходников вместо `docker tag` можно выполнить
`docker build -t lab-app:lab4 ./lab_2`.
Поэтому у приложения стоит `imagePullPolicy: Never`.
Если namespace уже существует, пропустить команду его создания.

Создать файл настроек (Bash):

```sh
cp lab_4/.env.example lab_4/.env
```

PowerShell:

```powershell
Copy-Item lab_4/.env.example lab_4/.env
```

В `.env` заменить учебный пароль на свой. Файл игнорируется Git.
Создать Secret, применить манифесты и дождаться готовности:

```sh
kubectl --context=lab4 -n lab4 create secret generic database --from-env-file=lab_4/.env
kubectl --context=lab4 -n lab4 apply -f lab_4/k8s/
kubectl --context=lab4 -n lab4 rollout status deployment/db --timeout=180s
kubectl --context=lab4 -n lab4 rollout status deployment/app --timeout=180s
kubectl --context=lab4 -n lab4 rollout status deployment/nginx --timeout=180s
kubectl --context=lab4 -n lab4 get pods,svc,pvc
kubectl --context=lab4 -n lab4 port-forward service/nginx 8080:80
```

Создание Secret выполняется один раз. При повторном запуске достаточно `apply`.
Изменение пароля в Secret само по себе не меняет пароль уже созданной базы на PVC.
Readiness `/health` проверяет HTTP-процесс, а доступность БД проверяется запросом `/`.
Пока БД недоступна, приложение отвечает на `/` кодом 503; после запуска БД
следующий запрос подключится заново. Аналог `depends_on` не нужен.

## Проверка

Оставить port-forward работающим, в другом терминале выполнить:

```sh
curl -f http://localhost:8080/health
curl -f http://localhost:8080/
curl -f http://localhost:8080/
```

В Windows PowerShell использовать `curl.exe` вместо `curl`.
Ожидается `ok`, затем `Visits: 1` и `Visits: 2` для новой базы.
Это ожидаемый пример, а не протокол выполненного запуска.

Проверка сохранения данных: запомнить последнее значение, пересоздать Pod базы:

```sh
kubectl --context=lab4 -n lab4 rollout restart deployment/db
kubectl --context=lab4 -n lab4 rollout status deployment/db --timeout=180s
curl -f http://localhost:8080/
```

Счётчик должен продолжиться, а не начаться с 1. PVC сохраняется при пересоздании Pod,
но это не резервная копия и не защита от удаления кластера.

## Если не запускается

```sh
kubectl --context=lab4 -n lab4 get pods,pvc
kubectl --context=lab4 -n lab4 get events --sort-by=.metadata.creationTimestamp
kubectl --context=lab4 -n lab4 logs deployment/app
kubectl --context=lab4 -n lab4 logs deployment/db
kubectl --context=lab4 -n lab4 logs deployment/nginx
```

`ErrImageNeverPull` у app означает, что нужно загрузить готовый образ командой `minikube -p lab4 image load lab-app:lab4`
именно в профиле `lab4`. `ImagePullBackOff` у nginx/db — проверить доступ
к Docker Hub. PVC должен иметь статус Bound. После изменения исходников
повторить сборку образа и `kubectl --context=lab4 -n lab4 rollout restart deployment/app`.

## Остановка и удаление

Остановить port-forward через Ctrl+C. Сохранить кластер и данные до следующего запуска:

```sh
minikube stop -p lab4
```

Полностью удалить приложение, **включая данные БД**:

```sh
kubectl --context=lab4 delete namespace lab4
```

## Что приложить к сдаче

После реального запуска сохранить в `lab_4/images/` скриншоты терминала:

1. `kubectl --context=lab4 -n lab4 get pods,svc,pvc` — три Ready Pod и Bound PVC.
2. Запросы curl к `/health` и `/` — `ok` и растущий счётчик.
3. Перезапуск БД и следующий curl — сохранение счётчика.

Запуск проверен 04.12.2026: все три Pod Ready, запросы из nginx прошли,
счётчик сохранился после перезапуска базы. Вывод команд — в `verification.txt`.
Скриншоты пока не получены. Не использовать скриншоты
из Лабы №2: они подтверждают Docker Compose, а не Kubernetes.

Отправить ветку в GitHub и открыть PR в `master`:

```sh
git push -u origin lab_4
```

В PR должны попасть `lab_4` и исходники `lab_2`, необходимые для сборки на другой машине.
Если репозиторий приватный, добавить `Smartslame` и `aduscias` в collaborators.
После создания PR отправить в Telegram @smartslame: `ФИО Лаба 4 <ссылка на PR>`.

Документация: [сборка образов внутри Minikube](https://minikube.sigs.k8s.io/docs/handbook/pushing/).
