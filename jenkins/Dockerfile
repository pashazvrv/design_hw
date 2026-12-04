FROM jenkins/jenkins:lts-jdk21
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv openssh-client sshpass curl git \
    && rm -rf /var/lib/apt/lists/* \
    && python3 -m venv /opt/ansible \
    && /opt/ansible/bin/pip install --no-cache-dir ansible-core==2.19.9
ARG ALLURE_VERSION=2.32.0
RUN curl --fail --location --retry 3 \
      "https://github.com/allure-framework/allure2/releases/download/${ALLURE_VERSION}/allure-${ALLURE_VERSION}.tgz" \
      -o /tmp/allure.tgz \
    && tar -xzf /tmp/allure.tgz -C /opt \
    && mv "/opt/allure-${ALLURE_VERSION}" /opt/allure \
    && rm /tmp/allure.tgz
ENV PATH="/opt/ansible/bin:/opt/allure/bin:${PATH}"
USER jenkins
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
