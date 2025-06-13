all: build

build:
	R CMD build .

check: build
	R CMD check --as-cran *.tar.gz

install: build
	R CMD INSTALL *.tar.gz

clean:
	rm -rf *.tar.gz
	rm -rf *.Rcheck
	rm -rf src/*.o
	rm -rf src/*.so
