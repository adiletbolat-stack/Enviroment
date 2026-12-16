FROM debian:bookworm-slim@sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        ca-certificates \
        latexmk=1:4.79-1 \
        texlive-fonts-recommended=2022.20230122-3 \
        texlive-latex-base=2022.20230122-3 \
        texlive-latex-extra=2022.20230122-4 \
        texlive-latex-recommended=2022.20230122-3 \
        texlive-pictures=2022.20230122-3 \
        texlive-publishers=2022.20230122-4 \
        poppler-utils=22.12.0-2+deb12u3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspace
