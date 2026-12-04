# Проверка 04.12.2026

Развёрнуто в Minikube: context lab4, namespace lab4, Kubernetes v1.35.1.
Использован готовый образ lab-app:lab4, уже загруженный на узел. Пересборки не было.

Все три пода app, db, nginx: Running, Ready 1/1. PVC pgdata: Bound, 1 GiB.
Запрос curl внутри пода nginx к /health вернул ok, два запроса к / — Visits: 1 и Visits: 2.
После rollout restart deployment/db и восстановления доступности БД запрос вернул
Visits: 3. Счётчик сохранился. При переключении Pod был краткий ответ 503.
Текущий вывод сохранён в verification.txt (следующий запрос вернул Visits: 4).
Скриншоты для сдачи следует добавить отдельно.

Локальный port-forward открыл порт 8080, но curl с хоста в среде агента завершился
таймаутом. Проверка curl внутри пода nginx прошла и подтверждает всю цепочку
nginx → Flask → PostgreSQL. Доступ через localhost с хоста здесь не подтверждён.
Его нужно проверить через port-forward из README в обычном терминале пользователя.

YAML разбирается без ошибок (8 ресурсов, по одному в каждом файле папки k8s/). git diff --check проходит.

После разделения: kubectl apply --dry-run=server -f lab_4/k8s/ прошёл для всех 8 объектов (unchanged).
