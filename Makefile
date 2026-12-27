.PHONY: check test prove reproduce fonts install

export PYTHONDONTWRITEBYTECODE := 1
RUN ?= uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python
DESTDIR ?=
INSTALLED := beonux-sans beonux-sans-mono beonux-sans-languages beonux-edition beonux-display
# The variable font holds every weight, so its fixed cuts would only show the family twice.
FILES = $(if $(filter beonux-display,$(1)),*-variable.ttf,*.ttf)

check:
	@python3 scripts/check-readme.py
	@python3 scripts/checksums.py --check
	@bash -n scripts/build-all.sh
	@python3 -m unittest tests.test_sources

test: check
	@$(RUN) -m unittest discover -s tests

prove:
	@PATH="$$HOME/.elan/bin:$$PATH" $(RUN) scripts/prove-fonts.py

# Beonux Display is original artwork kept here, so it has no outside source to rebuild from.
reproduce:
	@rm -rf build/fonts
	@RUN="$(RUN)" bash scripts/build-all.sh build/sources build/fonts
	@cd build/fonts && grep -v '  beonux-display/' ../../fonts/SHA256SUMS | shasum -a 256 --quiet -c -
	@echo "Every rebuilt font matches fonts/ byte for byte."

fonts:
	@rm -rf build/fonts
	@RUN="$(RUN)" bash scripts/build-all.sh build/sources build/fonts
	@cp -R build/fonts/. fonts/
	@python3 scripts/checksums.py

install:
	@$(foreach family,$(INSTALLED), \
		install -d "$(DESTDIR)/usr/share/fonts/$(family)" "$(DESTDIR)/usr/share/licenses/$(family)" && \
		install -m644 fonts/$(family)/$(call FILES,$(family)) "$(DESTDIR)/usr/share/fonts/$(family)/" && \
		install -m644 fonts/$(family)/OFL.txt "$(DESTDIR)/usr/share/licenses/$(family)/OFL.txt" &&) true
