/* How an OS made with Sierra Code starts: the loader (GRUB, or the virtual machine) finds this header, and jumps to _start on the bare machine. */
.text
.globl _start
.align 4
head:
  .long 0x1BADB002, 7, -(0x1BADB002 + 7), 0, 0, 0, 0, 0, 0, 800, 600, 32
_start:
  cli
  movl $stack_top, %esp
  pushl $0
  popfl
  fninit
  pushl %ebx
  pushl %eax
  call sierra_start
1: hlt
  jmp 1b

/* every interrupt puts its number on the stack; those without an error code of their own put a 0 first */
irq0: pushl $0; pushl $0; jmp common
irq1: pushl $0; pushl $1; jmp common
irq2: pushl $0; pushl $2; jmp common
irq3: pushl $0; pushl $3; jmp common
irq4: pushl $0; pushl $4; jmp common
irq5: pushl $0; pushl $5; jmp common
irq6: pushl $0; pushl $6; jmp common
irq7: pushl $0; pushl $7; jmp common
irq8: pushl $8; jmp common
irq9: pushl $0; pushl $9; jmp common
irq10: pushl $10; jmp common
irq11: pushl $11; jmp common
irq12: pushl $12; jmp common
irq13: pushl $13; jmp common
irq14: pushl $14; jmp common
irq15: pushl $0; pushl $15; jmp common
irq16: pushl $0; pushl $16; jmp common
irq17: pushl $17; jmp common
irq18: pushl $0; pushl $18; jmp common
irq19: pushl $0; pushl $19; jmp common
irq20: pushl $0; pushl $20; jmp common
irq21: pushl $21; jmp common
irq22: pushl $0; pushl $22; jmp common
irq23: pushl $0; pushl $23; jmp common
irq24: pushl $0; pushl $24; jmp common
irq25: pushl $0; pushl $25; jmp common
irq26: pushl $0; pushl $26; jmp common
irq27: pushl $0; pushl $27; jmp common
irq28: pushl $0; pushl $28; jmp common
irq29: pushl $29; jmp common
irq30: pushl $30; jmp common
irq31: pushl $0; pushl $31; jmp common
irq32: pushl $0; pushl $32; jmp common
irq33: pushl $0; pushl $33; jmp common
irq34: pushl $0; pushl $34; jmp common
irq35: pushl $0; pushl $35; jmp common
irq36: pushl $0; pushl $36; jmp common
irq37: pushl $0; pushl $37; jmp common
irq38: pushl $0; pushl $38; jmp common
irq39: pushl $0; pushl $39; jmp common
irq40: pushl $0; pushl $40; jmp common
irq41: pushl $0; pushl $41; jmp common
irq42: pushl $0; pushl $42; jmp common
irq43: pushl $0; pushl $43; jmp common
irq44: pushl $0; pushl $44; jmp common
irq45: pushl $0; pushl $45; jmp common
irq46: pushl $0; pushl $46; jmp common
irq47: pushl $0; pushl $47; jmp common
common:
  pusha
  pushl %esp
  call sierra_irq
  addl $4, %esp
  popa
  addl $8, %esp
  iret
.globl load_idt
load_idt:
  movl 4(%esp), %eax
  lidt (%eax)
  ret
.globl load_gdt
load_gdt:
  movl 4(%esp), %eax
  lgdt (%eax)
  movw $16, %ax
  movw %ax, %ds
  movw %ax, %es
  movw %ax, %fs
  movw %ax, %gs
  movw %ax, %ss
  ljmp $8, $2f
2: ret
.data
.align 4
.globl irq_table
irq_table:
  .long irq0
  .long irq1
  .long irq2
  .long irq3
  .long irq4
  .long irq5
  .long irq6
  .long irq7
  .long irq8
  .long irq9
  .long irq10
  .long irq11
  .long irq12
  .long irq13
  .long irq14
  .long irq15
  .long irq16
  .long irq17
  .long irq18
  .long irq19
  .long irq20
  .long irq21
  .long irq22
  .long irq23
  .long irq24
  .long irq25
  .long irq26
  .long irq27
  .long irq28
  .long irq29
  .long irq30
  .long irq31
  .long irq32
  .long irq33
  .long irq34
  .long irq35
  .long irq36
  .long irq37
  .long irq38
  .long irq39
  .long irq40
  .long irq41
  .long irq42
  .long irq43
  .long irq44
  .long irq45
  .long irq46
  .long irq47
.bss
.align 16
.skip 1048576
stack_top:
