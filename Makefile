.PHONY: test format

# Run pytest in the app container. Everything after "test" goes to pytest; put
# "--" first if it includes options, so make doesn't take them as its own:
#   make test
#   make test tests/test_services.py::test_reverse_geocode
#   make test -- -vs tests/test_services.py::test_reverse_geocode
test:
	docker compose run --rm app uv run pytest -vs $(filter-out test,$(MAKECMDGOALS))


format:
	docker compose run --rm app uv run ruff format .

# Let the pytest arguments pass as make goals without "No rule to make target".
%:
	@:
