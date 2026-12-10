FROM ubuntu:24.04

RUN apt-get update && apt-get install -y --no-install-recommends \
    openssh-server sudo findutils && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir /var/run/sshd && \
    useradd -m -s /bin/bash student && \
    echo "student:student" | chpasswd

RUN echo "vsosh{practice_suid_binary_found}" > /flag.txt && \
    chmod 0400 /flag.txt && \
    chown root:root /flag.txt

# Practice SUID binary (copy of base64)
RUN cp /usr/bin/base64 /usr/local/bin/b64reader && \
    chown root:root /usr/local/bin/b64reader && \
    chmod 4755 /usr/local/bin/b64reader

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D"]
