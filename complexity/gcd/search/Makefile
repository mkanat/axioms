CXX ?= c++
CXXFLAGS ?= -O3 -march=native -g
Z3_DIR ?= $(firstword $(wildcard ../../../.venv/lib/python*/site-packages/z3))
ifneq ($(Z3_DIR),)
CPPFLAGS += -isystem $(Z3_DIR)/include
LDFLAGS += -L$(Z3_DIR)/lib -Wl,-rpath,$(abspath $(Z3_DIR)/lib)
endif
FLAGS = -std=c++20 -Wall -Wextra -Wpedantic -fopenmp
LIBS = -lz3 -lgmpxx -lgmp
.PHONY: all check
all: build/gcd-search
build/%: %.cpp *.hpp Makefile
	mkdir -p build
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(FLAGS) $< -o $@ $(LDFLAGS) $(LIBS)
check: build/tests build/gcd-search build/sweep build/trends build/check-counts build/reverse
	./build/tests
	bash check-cli.sh
	bash check-trends.sh
	bash check-reverse.sh
	./build/gcd-search 4 --jobs 4 --quiet
	./build/gcd-search 5 --construct --minimize C --verify --quiet
	OMP_NUM_THREADS=2 ./build/sweep 15

.PHONY: check-lean
check-lean:
	mkdir -p build
	cd ../lean && lake build GCDOptimum && lake env lean ../search/Bound.lean && lake env lean ../search/Mediant.lean
	cd ../lean && lake env lean -R ../search -o ../search/build/Dyadic.olean ../search/Dyadic.lean
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean -R ../search -o ../search/build/Median.olean ../search/Median.lean'
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean -R ../search -o ../search/build/Affine.olean ../search/Affine.lean'
	cd ../lean && lake env lean -R ../search -o ../search/build/Bisect.olean ../search/Bisect.lean
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean -R ../search -o ../search/build/Reverse.olean ../search/Reverse.lean'
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean -R ../search -o ../search/build/Growth.olean ../search/Growth.lean'
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean ../search/Prices.lean'
	cd ../lean && lake env bash -c 'LEAN_PATH="../search/build:$$LEAN_PATH" lean ../search/Division.lean'
	cd ../lean && lake env bash -ec 'export LEAN_PATH="../search/build:$$LEAN_PATH"; \
		for name in Handoff Residues Population Tail Near Blocks Density Leading; do \
		lean -R ../search -o "../search/build/$$name.olean" "../search/$$name.lean"; done'

# Native integer benchmark needs only the standard library.
build/native: native.cpp patterns.hpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) -std=c++20 -Wall -Wextra -Wpedantic $< -o $@

.PHONY: check-patterns
check-patterns: build/pattern-costs build/native
	./build/pattern-costs > build/pattern-counts.csv
	cmp results/patterns/counts.csv build/pattern-counts.csv
	bash native-report.sh results/patterns/first.csv results/patterns/second.csv results/patterns/third.csv
