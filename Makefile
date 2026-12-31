.PHONY: licences check test coverage bench prove reproduce fonts install uninstall verify-install complexity

export PYTHONDONTWRITEBYTECODE := 1
RUN ?= uv run --no-project --with fonttools==4.69.1 --with brotli==1.2.1 python
DESTDIR ?=
PREFIX ?= /usr
INSTALLED := beonux-sans beonux-sans-mono beonux-sans-languages beonux-edition beonux-display beonux-serif

check:
	@python3 scripts/check-diagrams.py
	@python3 scripts/check-readme.py
	@python3 scripts/check-name.py
	@python3 scripts/check_names.py
	@python3 -I scripts/check_links.py
	@python3 -I scripts/check_versions.py
	@python3 -I scripts/check_dependencies.py
	@python3 scripts/checksums.py --check
	@bash -n scripts/build-all.sh
	@python3 -m unittest tests.test_sources

test: check
	@$(RUN) -m unittest discover -s tests

# Runs the tests again, and fails if a line of a Python program never runs in one.
coverage:
	@$(RUN) scripts/coverage.py 100

# How much room each family takes, and how long one font needs to open.
bench:
	@$(RUN) scripts/bench.py

prove:
	@PATH="$$HOME/.elan/bin:$$PATH" $(RUN) scripts/prove-fonts.py

# The lettering is original artwork kept here, so it has no outside source to rebuild from.
reproduce:
	@rm -rf build/fonts
	@RUN="$(RUN)" bash scripts/build-all.sh build/sources build/fonts
	@cd build/fonts && grep -v '  beonux-lettering/' ../../fonts/SHA256SUMS | shasum -a 256 --quiet -c -
	@echo "Every rebuilt font matches fonts/ byte for byte."
	@$(RUN) scripts/compare-inter.py build/sources/inter fonts/beonux-sans

fonts:
	@rm -rf build/fonts
	@RUN="$(RUN)" bash scripts/build-all.sh build/sources build/fonts
	@cp -R build/fonts/. fonts/
	@python3 scripts/checksums.py

install:
	@$(foreach family,$(INSTALLED), \
		install -d "$(DESTDIR)$(PREFIX)/share/fonts/$(family)" "$(DESTDIR)$(PREFIX)/share/licenses/$(family)" && \
		install -m644 fonts/$(family)/*.ttf "$(DESTDIR)$(PREFIX)/share/fonts/$(family)/" && \
		install -m644 fonts/$(family)/OFL.txt "$(DESTDIR)$(PREFIX)/share/licenses/$(family)/OFL.txt" &&) true

# Only what `make install` put there, and the folders once they are empty.
uninstall:
	@$(foreach file,$(foreach family,$(INSTALLED),$(patsubst fonts/%,share/fonts/%,$(wildcard fonts/$(family)/*.ttf)) share/licenses/$(family)/OFL.txt), \
		rm -f "$(DESTDIR)$(PREFIX)/$(file)";)
	@$(foreach family,$(INSTALLED), \
		rmdir "$(DESTDIR)$(PREFIX)/share/fonts/$(family)" "$(DESTDIR)$(PREFIX)/share/licenses/$(family)" 2>/dev/null || true;)

# Every listed font and its licence arrive, unchanged. pkg/try.sh also takes them away again.
verify-install:
	@stage="$(CURDIR)/build/stage" && \
		$(MAKE) --no-print-directory install DESTDIR="$$stage" && \
		for family in $(INSTALLED); do \
			for file in fonts/$$family/*.ttf; do cmp "$$file" "$$stage/usr/share/$$file" || exit 1; done; \
			cmp "fonts/$$family/OFL.txt" "$$stage/usr/share/licenses/$$family/OFL.txt" || exit 1; \
		done && \
		echo "[verify-install] Every font and licence is in $$stage."

# It needs rust-code-analysis-cli 0.0.25.
complexity:
	@python3 -I scripts/complexity_check.py

# Every file names its licence. Needs reuse 6.3.0.
licences:
	@reuse lint -q
