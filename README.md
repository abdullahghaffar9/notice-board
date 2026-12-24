# Notice Board

A small Flask application that stores notices in PostgreSQL, used to practise CI/CD and Kubernetes.

- `app/`: the application and its Dockerfile
- `selenium-tests/`: four browser tests and their Dockerfile
- `Jenkinsfile`, `deploy.sh`: lint, build, deploy to Docker, test, send email
- `jenkins/setup.sh`: adds the plugins, mail server and job to a Jenkins server
- `k8s/`: Deployments, Services, storage and the memory-based autoscaler

`ENABLE_LOAD_TEST` turns on `/load`, which holds memory on purpose to demonstrate autoscaling. Leave it off elsewhere.
