CROSS ?= arm-none-eabi-
HOSTCC ?= cc
WARN := -Wall -Wextra -Werror
TARGET := -mcpu=cortex-m0plus -mthumb -std=c11 -ffreestanding -Os -g3 \
          -ffunction-sections -fdata-sections -fno-common $(WARN) -isystem build/cmsis
LINK := -nostdlib -Tstm32g031g8.ld -Wl,--gc-sections,--print-memory-usage
SOURCES := $(wildcard src/*.c) src/startup.S
HEADERS := $(wildcard src/*.h)
HOST_TESTS := $(patsubst tests/%.c,build/%,$(wildcard tests/test_*.c))
SIM_SOURCES := sim/core.c src/measure.c src/burst.c src/monitor.c src/screen.c
SIM_HEADERS := sim/core.h

.PHONY: bench corners dashboard dashboard-edge all test check deps calibrated calibrated-bench calibrated-dashboard
bench: build/bench.elf build/bench.bin
corners: build/corners.elf build/corners.bin
dashboard: build/dashboard.elf build/dashboard.bin
# Lower-coverage comparison for bench supply tests.
dashboard-edge: build/dashboard-edge.elf build/dashboard-edge.bin
calibrated-bench: build/calibrated-bench.elf build/calibrated-bench.bin
calibrated-dashboard: build/calibrated-dashboard.elf build/calibrated-dashboard.bin
calibrated: calibrated-bench calibrated-dashboard
all: bench corners dashboard
check: test all
deps:
	python3 tools/cmsis.py

build:
	mkdir -p $@

build/bench.elf build/corners.elf build/dashboard.elf: override PROFILE :=
build/bench.elf build/calibrated-bench.elf: override MODE := PANEL_OFF
build/corners.elf: override MODE := PANEL_CORNERS
build/dashboard-edge.elf: override PROFILE := -DEDGE_PULSE
build/dashboard.elf build/dashboard-edge.elf build/calibrated-dashboard.elf: override MODE := PANEL_LIVE
build/calibrated-bench.elf build/calibrated-dashboard.elf: build/calibration.h
build/calibrated-bench.elf build/calibrated-dashboard.elf: override PROFILE := -DCALIBRATED -Ibuild

build/calibration.h:
	@echo "Missing measured profile. See CALIBRATION.md and tools/calibrate.py --help." >&2
	@exit 1

build/%.elf: $(SOURCES) $(HEADERS) stm32g031g8.ld Makefile tools/cmsis.py | build deps
	$(CROSS)gcc $(TARGET) $(PROFILE) -DPANEL_MODE=$(MODE) $(SOURCES) $(LINK) -Wl,-Map=$(@:.elf=.map) -lgcc -o $@

build/%.bin: build/%.elf tools/check_image.py
	$(CROSS)objcopy -O binary $< $@
	python3 tools/check_image.py $@

build/test_ntc build/test_calibration: build/test_%: tests/test_%.c src/measure.c $(HEADERS) Makefile | build
	$(HOSTCC) -std=c11 -pedantic $(WARN) -O2 -Isrc $(filter %.c,$^) -lm -o $@

build/test_sim build/test_large: build/test_%: tests/test_%.c $(SIM_SOURCES) $(SIM_HEADERS) $(HEADERS) Makefile | build
	$(HOSTCC) -std=c11 -pedantic $(WARN) -O2 -Isrc -Isim $(filter %.c,$^) -o $@

build/test_endurance: src/screen.c
build/test_endurance build/test_response: src/monitor.c
build/test_burst build/test_endurance build/test_response: build/test_%: tests/test_%.c src/burst.c src/measure.c $(HEADERS) Makefile | build
	$(HOSTCC) -std=c11 -pedantic $(WARN) -O2 -Isrc $(filter %.c,$^) -lm -o $@

build/test_%: tests/test_%.c src/%.c $(HEADERS) Makefile | build
	$(HOSTCC) -std=c11 -pedantic $(WARN) -O2 -Isrc $(filter %.c,$^) -o $@

test: $(HOST_TESTS)
	@set -e; for t in $^; do echo "$$t"; "$$t"; done
	python3 tests/test_calibrate.py

.DELETE_ON_ERROR:

.PHONY: smoke
smoke: all dashboard-edge
	python3 tests/smoke.py $(CROSS)nm

# Independent desktop build. No Arm tools, CMSIS download or probe.
CLANG ?= clang
SIM_API := reset step pixels edge_pixels pressure temperature p_alert t_alert inverted scan_ms \
           frame_age_ms adc_pressure adc_excitation adc_ntc pressure_cbar temperature_decic \
           normalized_mv ntc_deciohm sensor_mv flags temperature_step \
           codes feed low_cbar min_cbar max_decic input_mv vdda_mv
.PHONY: simulator check-sim
simulator: build/simulator.html

build/simulator.wasm: $(SIM_SOURCES) $(SIM_HEADERS) $(HEADERS) Makefile | build
	$(CLANG) --target=wasm32 -std=c11 -mbulk-memory -ffreestanding -nostdlib -Oz $(WARN) -Isrc \
	    -Wl,--no-entry $(foreach f,$(SIM_API),-Wl,--export=sim_$(f)) $(SIM_SOURCES) -o $@

build/simulator.html: build/simulator.wasm sim/index.html sim/style.css sim/replay.js sim/electrical.js sim/app.js sim/package.py
	python3 sim/package.py $< $@

check-sim: simulator build/test_sim build/test_large
	build/test_sim
	build/test_large
	node tests/test_sim.js
	node tests/test_electrical.js

.PHONY: studies
studies:
	python3 tools/ntc_study.py --check
	python3 tools/pressure_study.py --check

.PHONY: check-spi verify
check-spi: dashboard dashboard-edge build/simulator.wasm
	python3 tests/smoke.py $(CROSS)nm --compare

verify: deps
	HOSTCC="$(HOSTCC)" CLANG="$(CLANG)" CROSS="$(CROSS)" python3 tools/verify.py

# The only SWD target is U4 on OIL LINK. Normal builds never access USB.
OPENOCD ?= openocd
FLASH_TARGETS := flash-bench flash-corners flash-dashboard flash-dashboard-edge flash-calibrated-bench flash-calibrated-dashboard
.PHONY: debug-oil probe-oil $(FLASH_TARGETS)

probe-oil:
	$(OPENOCD) -f tools/oil-link.cfg -c "oil_check; shutdown"

$(FLASH_TARGETS): flash-%: %
	$(OPENOCD) -f tools/oil-link.cfg -c "oil_flash $*"

debug-oil:
	$(OPENOCD) -f tools/oil-link.cfg -c "oil_check"
