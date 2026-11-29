# Build the overlapping-path search tool (needs MPFR and GMP; on macOS: brew install mpfr).
CXX ?= g++-15
PREFIX ?= $(shell brew --prefix 2>/dev/null || echo /usr/local)
CXXFLAGS ?= -O2 -std=c++17 -Wall -Wextra
CPPFLAGS += -I../common -I$(PREFIX)/include
LDFLAGS += -L$(PREFIX)/lib
LDLIBS += -lmpfr -lgmp

BUILD := build
BIN := $(BUILD)/mope_search

$(BIN): src/main.cpp ../common/geometry.hpp ../common/mp.hpp ../common/unfold.hpp
	@mkdir -p $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -o $@ src/main.cpp $(LDFLAGS) $(LDLIBS)

clean:
	rm -rf $(BUILD)

.PHONY: clean
