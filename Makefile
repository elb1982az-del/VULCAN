.PHONY: install demo test

install:
	./scripts/install.sh

demo:
	./scripts/demo.sh

test:
	python3 -m unittest discover -s tests -v
