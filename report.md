# ICS Lab3 实验报告

实验环境为 WSL2 Ubuntu（x86-64），使用课程提供的二进制和 GDB。

## 1. 观察 `input` 的栈帧

`bt` 显示 `input` 由 `main` 调用。`call` 先把下一条指令的地址压栈。进入 `input` 后，`push rbp` 保存 `main` 的帧指针，`mov rbp, rsp` 建立新帧，`sub rsp, 0x10` 为局部变量留出空间。此时 `[rbp]` 是保存的帧指针，`[rbp+8]` 是返回地址。

单步观察到 `leave` 恢复调用者的 `rbp`，并使 `rsp` 指向返回地址。随后 `ret` 从栈顶取出该地址，`rip` 回到 `main` 中 `call input` 后的指令。

![图1](img/01-input-frame.png)

![图2](img/02-call-retaddr.png)

![图3](img/03-leave-ret.png)

## 2. 不同长度的输入

| 输入长度 | 实测现象 |
| --- | --- |
| 20 字节 | 本轮输出 `0`，随后读到 EOF，退出码为 `0`。 |
| 32 字节 | `input` 在 `ret` 处触发 `SIGSEGV`，退出码为 `139`。 |

`gets` 在保存输入时没有检查缓冲区容量，两次都发生了越界写。较短输入破坏了保存的帧指针，返回地址仍有效。较长输入破坏了返回地址，因此在 `ret` 处报错。`eval` 中的长度限制发生在读入之后。

![图4](img/04-len20.png)

![图5](img/05-len32.png)

![图6](img/06-len32-crash.png)

## 3. 执行 `./malware`

沿 `dark-calc` 已有的外部命令执行路径分析控制流，重点观察输入如何影响最终启动的子进程。进程树显示 `dark-calc` 经由 `sh` 启动了 `malware`，终端打印课程的引爆成功提示，退出码为 `0`。

![图8](img/08-malware.png)

## 4. 检查 `main` 的机器码

| 指令 | 机器码 | 长度 |
| --- | --- | ---: |
| `push rbp` | `55` | 1 字节 |
| `mov rbp, rsp` | `48 89 e5` | 3 字节 |
| `mov eax, 0` | `b8 00 00 00 00` | 5 字节 |

逐字节查看内存后，对前三条指令单步。`rip` 相对 `main` 入口的偏移依次为 `0 → 1 → 4 → 9`，与机器码长度一致。

![图7](img/07-main-code.png)

## 5. 栈空间执行

以栈页可执行为前提，通过 GDB 对照 `rip` 和栈地址范围，确认程序进入栈空间执行。终端打印 `Hope A will be your grade!`，随后发生段错误，退出码为 `139`。

![图9](img/09-stack-gdb.png)

![图10](img/10-stack-run.png)

## 6. ROP

`dark-calc-nx` 的栈页没有执行权限。复用程序已有的可执行指令片段，通过连续返回连接控制流。终端打印 `Hope A will be your grade!`，退出码为 `128`。这说明 NX 限制了栈上的指令执行，程序已有的代码仍可被执行。

![图11](img/11-rop.png)

## 7. Canary

把 `dark-log` 的读入和日志复制分开观察。`gets` 越界会损坏栈内数据，而后续复制的位置取决于 `len`。栈保护校验只检查 canary 的值，因此其他栈数据仍可能受影响。终端打印 `Hope A will be your grade!`，随后发生段错误，退出码为 `139`。

把 `len` 放到输入数组的低地址侧，可以避免它被该数组向高地址的越界写直接覆盖。修复时应同时限制输入长度，并校验日志复制的目标范围。

![图12](img/12-canary-gdb.png)

![图13](img/13-canary-run.png)
