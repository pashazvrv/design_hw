FROM python:3.12-slim-bookworm
RUN pip install --no-cache-dir packaging==25.0
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-server sudo supervisor \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash deploy \
    && echo 'deploy ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/deploy \
    && chmod 0440 /etc/sudoers.d/deploy \
    && mkdir -p /run/sshd /var/log/supervisor \
    && printf 'PasswordAuthentication yes\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/lab.conf
COPY supervisord.conf /etc/supervisor/supervisord.conf
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 22 8080
ENTRYPOINT ["/bin/sh", "/entrypoint.sh"]
