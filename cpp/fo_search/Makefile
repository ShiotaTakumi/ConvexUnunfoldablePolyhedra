# Build fo_search (first-order search for small caps; double precision, no libraries).
CXX ?= g++-15
CXXFLAGS ?= -O3 -std=c++17 -ffp-contract=off -Wall -Wno-unused-parameter -Wno-unused-function

BUILD := build
BIN := $(BUILD)/fo_search

PREFIX ?= $(shell brew --prefix 2>/dev/null || echo /usr/local)

all: $(BIN) $(BUILD)/fo_table $(BUILD)/fo_frame

$(BUILD)/fo_frame: src/frame.cpp ../common/mp.hpp
	@mkdir -p $(BUILD)
	$(CXX) $(CXXFLAGS) -I../common -I$(PREFIX)/include -o $@ src/frame.cpp -L$(PREFIX)/lib -lmpfr -lgmp

$(BIN): src/main.cpp
	@mkdir -p $(BUILD)
	$(CXX) $(CXXFLAGS) -o $@ src/main.cpp

$(BUILD)/fo_table: src/table.cpp
	@mkdir -p $(BUILD)
	$(CXX) $(CXXFLAGS) -o $@ src/table.cpp

clean:
	rm -rf $(BUILD)

.PHONY: all clean
