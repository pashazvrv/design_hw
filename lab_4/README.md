# Лаба 4. Запуск приложения в Kubernetes

Перенес свое приложение из лабы 2 (https://github.com/pashazvrv/design_hw/pull/2)

Схема запроса: `curl → nginx:80 → app:8080 → db:5432`.
`GET /health` возвращает `ok`, `GET /` добавляет посещение в PostgreSQL
и возвращает `Visits: N`.

В папке `k8s/` находятся манифесты для кубера.


## Запуск

```sh
minikube start -p lab4 --driver=docker --cpus=2 --memory=3072
docker tag pashazvrv/lab-app:1.0.0 lab-app:lab4
minikube -p lab4 image load lab-app:lab4
kubectl --context=lab4 create namespace lab4
```

![Запуск Minikube](images/01-minikube-start.png)

Применение каждого манифеста

```sh
kubectl --context=lab4 create namespace lab4
kubectl --context=lab4 -n lab4 create secret generic database --from-env-file=.env
kubectl --context=lab4 -n lab4 apply -f ./k8s/

kubectl --context=lab4 -n lab4 rollout status deployment/db --timeout=180s
kubectl --context=lab4 -n lab4 rollout status deployment/app --timeout=180s
kubectl --context=lab4 -n lab4 rollout status deployment/nginx --timeout=180s

kubectl --context=lab4 -n lab4 get pods,svc,pvc
kubectl --context=lab4 -n lab4 port-forward service/nginx 8080:80
```
![Создание Secret](images/02-create-secret.png)
![Применение манифестов](images/03-apply-manifests.png)

![Готовые поды, сервисы и PVC](images/04-pods-services-pvc.png)


После порт-форварда:
![Приложение в браузере](images/05-application-browser.png)


```sh
kubectl --context=lab4 -n lab4 rollout restart deployment/db
kubectl --context=lab4 -n lab4 rollout status deployment/db --timeout=180s
curl -f http://localhost:8080/
```
