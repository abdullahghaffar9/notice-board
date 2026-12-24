#!/usr/bin/env bash
# Add what this pipeline needs to an existing Jenkins server: plugins, mail server, settings, job.
set -euo pipefail
cd "$(dirname "$0")"

# Mailpit receives the emails and shows them in a web inbox, reachable only from this machine.
docker rm -f mailpit >/dev/null 2>&1 || true
docker run -d --name mailpit --restart unless-stopped \
  -p 127.0.0.1:1025:1025 -p 127.0.0.1:8025:8025 axllent/mailpit

jar=jenkins-plugin-manager-2.17.0.jar
base=https://github.com/jenkinsci/plugin-installation-manager-tool/releases/download/2.17.0
(cd /tmp && curl -fsSLO "$base/$jar" && curl -fsSL "$base/$jar.sha256" | awk -v f=$jar '{print $1 "  " f}' | sha256sum -c)
sudo java -jar /tmp/$jar --war /usr/share/java/jenkins.war \
  --plugin-download-directory /var/lib/jenkins/plugins --plugins email-ext warnings-ng
sudo install -D -o jenkins -g jenkins -m 644 configure.groovy /var/lib/jenkins/init.groovy.d/notice-board.groovy
sudo chown -R jenkins:jenkins /var/lib/jenkins/plugins /var/lib/jenkins/init.groovy.d
sudo systemctl restart jenkins
sudo rm /var/lib/jenkins/init.groovy.d/notice-board.groovy
sudo journalctl -u jenkins --since "-5 min" --no-pager | grep "notice-board:"
