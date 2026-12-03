# Диагностика ошибок

Я записал ошибки, с которыми столкнулся при выполнении работы.

Ошибка 1: команда `docker compose version` вывела `docker: unknown command: docker compose`. Я проверил `dpkg -l docker-compose-plugin` и увидел, что плагин не установлен. Причиной было отсутствие компонента Compose. Я установил `docker-compose-v2` из репозитория Ubuntu, после чего версия стала доступна.

Ошибка 2: `sudo docker pull nginx:alpine` и `sudo docker pull busybox:latest` заканчивались сообщением `net/http: TLS handshake timeout` к `registry-1.docker.io`. При этом `curl -I https://registry-1.docker.io/v2/` и `openssl s_client` из той же виртуальной машины работали. Я проверил DNS, состояние службы и файл `/etc/docker/daemon.json`. Причиной я счел сетевые параметры NAT VirtualBox. Я добавил в конфигурацию Docker `mtu` 1350 и зеркало `https://mirror.gcr.io`, перезапустил службу. После этого образ скачался.

Ошибка 3: во время перезапуска службы Docker конфигурационный файл на короткое время содержал некорректное содержимое, из-за чего `dockerd` не стартовал с сообщением `invalid character 'x' looking for beginning of value`. Я восстановил корректный JSON, выполнил `systemctl reset-failed docker` и снова запустил службу.

Ошибка 4: виртуальная машина один раз выключилась во время загрузки образа. Я проверил состояние через `VBoxManage showvminfo`, обнаружил `poweroff` и остаточную блокировку сессии. После завершения зависшего процесса VirtualBoxVM я снова запустил машину в режиме headless и продолжил работу.

Ошибок с запуском nginx, портом 8080 и логами не было. Контейнер `up04-web` я удалил только после проверки, массовые команды очистки не применял.
