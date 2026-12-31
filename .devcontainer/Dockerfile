# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
RUN apt-get update -qq \
    && apt-get install -y --no-install-recommends ca-certificates git make python3 python3-venv
# The two packages that read a font, by the digests that CI uses. RUN tells the Makefile to use this Python, not uv.
COPY requirements-checks.txt /tmp/requirements-checks.txt
RUN python3 -m venv /opt/fonts \
    && /opt/fonts/bin/pip install --quiet --require-hashes --only-binary :all: -r /tmp/requirements-checks.txt
ENV PATH=/opt/fonts/bin:$PATH RUN=python
USER ubuntu
