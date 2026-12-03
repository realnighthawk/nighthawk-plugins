.DEFAULT_GOAL := check
.PHONY: check

# Lint and test the harness editions. CI runs this in check.yml and before the image is published.
check:
	python3 tools/lint.py
	python3 -m pytest -q
