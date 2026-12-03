# Установка и проверка Docker

Я не стал заново устанавливать Docker Engine, потому что он уже был в системе: `docker --version` показал 29.1.3, а `systemctl status docker --no-pager` показал службу active (running). Конфликтующие пакеты я не удалял, потому что установленный `docker.io` и потому что удаление нужно согласовывать отдельно.

Команды официального репозитория я не выполнял: Docker уже работал из пакета Ubuntu `docker.io` версии 29.1.3. Вместо этого я проверил версию и состояние службы.

Compose отсутствовал. Я установил пакет из репозитория Ubuntu командой `sudo apt install -y docker-compose-v2`. После этого `docker compose version` показал версию 2.40.3+ds1-0ubuntu1~24.04.1.

Версия Docker: 29.1.3.

Версия Compose: 2.40.3.

Статус службы: active (running). Я проверил это через `systemctl is-active docker`.

Ошибки при установке: прямой установки Docker не было. При попытке скачать образы `nginx:alpine` и `busybox:latest` я получил `net/http: TLS handshake timeout` к `registry-1.docker.io`. Причина в сети виртуальной машины NAT, а не в отсутствии пакетов. Я описал диагностику в `troubleshooting.md`.

Что я исправил: добавил в `/etc/docker/daemon.json` параметр `mtu` со значением 1350 и зеркало `https://mirror.gcr.io`. После перезапуска службы образ `nginx:alpine` скачался успешно.
