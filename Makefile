# Agon build (agondev): src/ -> bin/xmas.bin. Run through tools/build.py.
NAME = xmas
LDHAS_ARG_PROCESSING = 0
LDHAS_EXIT_HANDLER = 0
include $(shell agondev-config --makefile)
CFLAGS += -Wall -Wextra -O2
