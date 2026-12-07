# Match the verified V1.1.1 build's Ubuntu release and key package versions.
FROM ubuntu:24.04
LABEL org.opencontainers.image.source="https://github.com/JewSoft/kindle-library"
ENV DEBIAN_FRONTEND=noninteractive QT_QPA_PLATFORM=offscreen MPLBACKEND=Agg
RUN apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 update \
 && apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30 install -y \
    calibre=7.6.0+ds-1build1 \
    calibre-bin=7.6.0+ds-1build1 \
    python3-matplotlib=3.6.3-1ubuntu5 \
    python3-numpy=1:1.26.4+ds-6ubuntu1 \
    fonts-noto-cjk=1:20230817+repack1-3 \
 && dpkg-query -W > /kindle-package-versions.txt \
 && ebook-convert --version \
 && /usr/bin/python3 -c 'import matplotlib,numpy; print(matplotlib.__version__,numpy.__version__)' \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
WORKDIR /workspace
