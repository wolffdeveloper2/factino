# this is cool compiler

code = """
define prompt "say something:";
define msg1 "you said:";
out prompt;
in;
out msg1;
write input;
exit
"""

data = """section .data
newline db 10
input_len equ 128
"""
bss = """section .bss
input resb 128
"""
asm = """section .text
global _start
_start:
"""

label = False
instring = False
define = False
define2 = False
out = False
write = False

for line in code.split("\n"):
    if line.strip() == "":
        continue
        
    asm += "\n"
    token = ""
    
    for char in line:
        token += char

        if char == '"':
            instring = not instring
        
        if label:
            if token == " ":
                token = ""
            elif not token == ":":
                asm += token
                token = ""
            elif token.endswith(":"):
                asm += ":"
                label = False

        elif define:
            if token == " ":
                token = ""
            elif token.endswith(" ") and not instring:
                #data += token
                define2 = True
                define = False
                #token = ""
            continue

        elif define2:
            if token == " ":
                token = ""
            elif token.endswith(";") and not instring:
                first = ""
                last = ""
                last_mode = False
                for i in token:
                    if i == " ":
                        last_mode = True
                    if last_mode:
                        last += i
                    else:
                        first += i

                first = first.strip()
                last = last.strip().rstrip(';')
            
                define2 = False
                data += f"{first} db {last}\n{first}_len equ $ - {first}\n"

        elif out:
            if token == " ":
                token = ""
            elif token.endswith(";"):
                if token == "input;":
                    asm += """mov rax, 1
mov rdi, 1
mov rsi, input
mov rdx, rbx
syscall
mov rax, 1
mov rdi, 1
mov rsi, newline
mov rdx, 1
syscall"""
                else:
                    asm += f"""mov rax, 1
mov rdi, 1
mov rsi, {token.rstrip(';')}
mov rdx, {token.rstrip(';')}_len
syscall
mov rax, 1
mov rdi, 1
mov rsi, newline
mov rdx, 1
syscall"""
                token = ""
                out = False
                
        elif write:
            if token == " ":
                token = ""
            elif token.endswith(";"):
                if token == "input;":
                    asm += """mov rax, 1
mov rdi, 1
mov rsi, input
mov rdx, rbx
syscall"""
                else:
                    asm += f"""mov rax, 1
mov rdi, 1
mov rsi, {token.rstrip(';')}
mov rdx, {token.rstrip(';')}_len
syscall"""
                token = ""
                write = False
                    

        if token == " ":
            token = ""

        elif token in ("mov ", "cmp ", "jmp ", "add ", "sub "):
            asm += line
            break

        elif token == "syscall":
            asm += token
            break

        elif token == "label ":
            label = True
            token = ""

        elif token == "define ":
            define = True
            token = ""

        elif token == "exit":
            asm += """mov rax, 60
mov rdi, 0
syscall"""
            token = ""

        elif token == "stdout":
            asm += "mov rdi, 1"
            token = ""
        elif token == "stdin":
            asm += "mov rdi, 0"
            token = ""
        elif token == "stderr":
            asm += "mov rdi, 2"
            token = ""

        elif token == "out ":
            out = True
            token = ""

        elif token == "write ":
            write = True
            token = ""

        elif token == "in;":
            asm += """mov rax, 0
mov rdi, 0
mov rsi, input
mov rdx, 128
syscall
mov rbx, rax"""
            token = ""

print(data.strip() + "\n\n" + bss.strip() + "\n\n" + asm.strip())
