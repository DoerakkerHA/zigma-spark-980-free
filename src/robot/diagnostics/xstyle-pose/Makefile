ARM_CC ?= ../../build/toolchain/armv5-eabi--musl--stable-2026.08-1/bin/arm-linux-gcc
HOST_CC ?= cc
KIT := build/xstyle-issue16-pose-kit
.PHONY: package test
package:
	mkdir -p $(KIT)
	$(ARM_CC) -static -Os -Wall -Wextra -Werror pose-probe.c -o $(KIT)/pose-probe-arm
	cp pose-probe.c capture.sh decode.py README.txt $(KIT)/
	cd $(KIT) && sha256sum README.txt capture.sh decode.py pose-probe-arm pose-probe.c > SHA256SUMS
	python3 -c "import shutil; shutil.make_archive('build/xstyle-issue16-pose-kit', 'zip', 'build', 'xstyle-issue16-pose-kit')"
test:
	mkdir -p build
	$(HOST_CC) -Wall -Wextra -Werror test-probe.c -o build/test-probe
	build/test-probe
	sh -n capture.sh
