FROM ubuntu:24.04

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server findutils python3 && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir /var/run/sshd && \
    useradd -m -s /bin/bash student && \
    echo "student:student" | chpasswd

# 7 hidden "toys" across /opt, /var, /srv with exact permission masks
RUN mkdir -p /opt/tree /var/cache/gifts /srv/atelier && \
    touch /opt/tree/star.toy && chmod 0777 /opt/tree/star.toy && \
    touch /var/cache/gifts/bell.toy && chmod 0333 /var/cache/gifts/bell.toy && \
    touch /srv/atelier/cone.toy && chmod 0111 /srv/atelier/cone.toy && \
    mkdir /opt/tree/garland_dir && chmod 0505 /opt/tree/garland_dir && \
    mkdir /var/cache/gifts/sticky_box && chmod 1777 /var/cache/gifts/sticky_box && \
    touch /srv/atelier/suid_sgid.toy && chmod 6711 /srv/atelier/suid_sgid.toy && \
    touch /opt/tree/locked.toy && chmod 0000 /opt/tree/locked.toy

COPY submit.py /usr/local/bin/submit
RUN chmod 755 /usr/local/bin/submit

COPY motd /etc/motd
RUN echo "cat /etc/motd" >> /home/student/.bashrc

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]
