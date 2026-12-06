FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends asterisk asterisk-core-sounds-en-wav python3 sqlite3 ca-certificates && rm -rf /var/lib/apt/lists/*
CMD ["sh","-lc","mkdir -p /var/lib/asterisk/rcs /var/log/asterisk /var/spool/asterisk /var/run/asterisk && chown -R asterisk:asterisk /var/lib/asterisk/rcs /var/log/asterisk /var/spool/asterisk /var/run/asterisk && exec /usr/sbin/asterisk -f -U asterisk -G asterisk -vvv"]
