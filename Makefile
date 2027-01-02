.PHONY: check

# Run the same checks as CI (.github/workflows/ci.yaml)
check:
	uv run --no-sync black --check scripts
	uv run --no-sync ruff check scripts
	uv run --no-sync ty check scripts
