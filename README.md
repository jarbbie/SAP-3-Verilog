# SAP-3

Intel 8085 microprocessor in nutshell.

## === DIAGRAM ===

![Diagram](assets/diagram.png)

## === NOTES ===

1. Removed active-low to mimic consistent modern design
2. Using Microcoded ROM design and Condition Embeded Instruction same as 8085 for robustness and scalability

Suggestion: Configuring simulation runtime `xsim.simulate.runtime` in Vivado setting to be able to see the whole execution in the visualizer. 100ms is recommended.
![Simulation Runtime Configuration](assets/config.png)

## === INSTRUCTIONS GUIDE ===

Images from [Austin Morlan - Building an FPGA Computer: SAP-3](https://austinmorlan.com/posts/fpga_computer_sap3/)

### Descriptive Table

[Descriptive Instruction Table](assets/desc_ins_table.png)

### Hexadecimal Table
![Hexadecimal Instruction Table](assets/hex_ins_table.png)

## === TESTING ===

Simple test program contains:

- System I/O: OUT HLT
- Control flow: JNZ, JMP
- Memory & Reg: LXI , LDAX , MVI , MOV, Array
- Math: CPI, INR

![Program Test](assets/program_test.png)

Special thanks to Austin Morlan implementations and Robert Malvino the author of Digital Computer Electronics. Above all, my best friend Gemini✨.

