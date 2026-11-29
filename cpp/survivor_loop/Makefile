# Build survivor_loop. It compiles SpanningTree.cpp and includes the headers of
# CountingNonoverlappingUnfoldings, fetched by `make deps` at the top level into third_party/
# (read only; objects are written here, not there).
CXX ?= g++-15
PREFIX ?= $(shell brew --prefix 2>/dev/null || echo /usr/local)
COUNTING_REPO ?= $(abspath ../../third_party/CountingNonoverlappingUnfoldings)
CXXFLAGS ?= -O3 -std=c++17 -Wall -Wno-unused-parameter
CPPFLAGS += -I../common -I$(PREFIX)/include \
	-I$(COUNTING_REPO)/lib/tdzdd/include \
	-I$(COUNTING_REPO)/lib/frontier_basic_tdzdd \
	-I$(COUNTING_REPO)/cpp/spanning_tree_zdd/src
LDFLAGS += -L$(PREFIX)/lib
LDLIBS += -lmpfr -lgmp

BUILD := build
BIN := $(BUILD)/survivor_loop
ST_SRC := $(COUNTING_REPO)/cpp/spanning_tree_zdd/src/SpanningTree.cpp

$(BIN): src/main.cpp src/branch_filter.hpp $(BUILD)/SpanningTree.o ../common/geometry.hpp ../common/mp.hpp ../common/unfold.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -o $@ src/main.cpp $(BUILD)/SpanningTree.o $(LDFLAGS) $(LDLIBS)

$(BUILD)/fo_zdd: src/fo_zdd.cpp src/branch_filter.hpp $(BUILD)/SpanningTree.o ../common/mp.hpp
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -o $@ src/fo_zdd.cpp $(BUILD)/SpanningTree.o $(LDFLAGS) $(LDLIBS)

all: $(BIN) $(BUILD)/fo_zdd

$(BUILD)/SpanningTree.o: $(ST_SRC)
	@mkdir -p $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c -o $@ $(ST_SRC)

clean:
	rm -rf $(BUILD)

.PHONY: all clean
