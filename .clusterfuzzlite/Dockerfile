# OSS-Fuzz Python builder (Atheris included), pinned by digest.
FROM gcr.io/oss-fuzz-base/base-builder-python@sha256:30ece0bc85d3fb059d89931e509c5e3b367434de2fa69a23d83eed61e44fe6f6
COPY . $SRC/beonux-fonts
WORKDIR $SRC/beonux-fonts
RUN pip3 install --require-hashes --no-deps --only-binary :all: -r .clusterfuzzlite/requirements.txt
COPY .clusterfuzzlite/build.sh $SRC/
