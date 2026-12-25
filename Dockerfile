FROM debian:bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends cowsay fortune-mod fortunes-min netcat-openbsd \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --uid 10001 --no-create-home app

ENV PATH="/usr/games:${PATH}"
COPY --chmod=0755 wisecow.sh /app/wisecow.sh

# the script creates a FIFO in the working directory, so it must be writable
WORKDIR /tmp
USER 10001
EXPOSE 4499
CMD ["/app/wisecow.sh"]
