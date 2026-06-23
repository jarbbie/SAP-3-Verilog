import os

# =============================================================================
# 1. THE HARDWARE PIN MAP
# =============================================================================
PINS = {
    'check_cond': 49, 'u_reset': 48,
    'ew': 47, 'ez': 46, 'lw': 45, 'lz': 44,
    'ep_data_hi': 43, 'ep_data_lo': 42,
    'alu_to_a': 36, 'ea': 35, 'la': 34, 'lact': 33, 'ltmp': 32, 'lflgs': 31,
    'lout': 30,
    'ebc': 29, 'ede': 28, 'ehl': 27,
    'eb': 26, 'ec': 25, 'ed': 24, 'ee': 23, 'eh': 22, 'el': 21,
    'lb': 20, 'lc': 19, 'ld': 18, 'le': 17, 'lh': 16, 'll': 15,
    'lir': 14,
    'lmar': 13, 'lmdr': 12, 'rmdr': 11, 'we': 10, 'emdr': 9,
    'cs': 8, 'ds': 7, 'es': 6, 'ls_hi': 5, 'ls_lo': 4,
    'cp': 3, 'ep': 2, 'lp_hi': 1, 'lp_lo': 0
}

ALU_OPS = {
    'ADD': 0x00, 'ADC': 0x01, 'SUB': 0x02, 'SBB': 0x03,
    'ANA': 0x04, 'XRA': 0x05, 'ORA': 0x06, 'CMP': 0x07,
    'RLC': 0x08, 'RRC': 0x09, 'RAL': 0x0A, 'RAR': 0x0B,
    'DAA': 0x0C, 'CMA': 0x0D, 'STC': 0x0E, 'CMC': 0x0F,
    'INR': 0x10, 'DCR': 0x11
}

# =============================================================================
# 2. THE COMPILER ENGINE
# =============================================================================
rom = [0] * 4096

def compile_word(active_pins, alu_op=None):
    word = 0
    for pin in active_pins:
        if pin not in PINS:
            print(f"ERROR: Pin '{pin}' is not recognized!")
            exit(1)
        word |= (1 << PINS[pin])
        
    if alu_op:
        if alu_op not in ALU_OPS:
            print(f"ERROR: ALU Operation '{alu_op}' is not recognized!")
            exit(1)
        word |= (ALU_OPS[alu_op] << 37)
        
    return word

def microcode(opcode, step, active_pins, alu_op=None):
    if step < 0 or step > 15:
        print("ERROR: Step must be between 0 and 7.")
        exit(1)
    address = (opcode << 4) | step
    rom[address] = compile_word(active_pins, alu_op)

# =============================================================================
# 3. THE INSTRUCTION SET ARCHITECTURE (ISA)
# =============================================================================

# --- THE MASTER FETCH CYCLE (Steps 0, 1, 2) ---
# CRITICAL: Without this, the CPU cannot read RAM!
microcode(opcode=0x00, step=0, active_pins=['ep', 'lmar'])          
microcode(opcode=0x00, step=1, active_pins=['rmdr', 'cp'])          
microcode(opcode=0x00, step=2, active_pins=['emdr', 'lir'])         

# --- NOP: No Operation (00H) ---
# Prevents the CPU from crashing if it encounters empty memory
microcode(opcode=0x00, step=3, active_pins=['u_reset'])

# --- HLT: Halt the CPU (76H) ---
# CRITICAL: Tells the Vivado testbench exactly when to shut down
microcode(opcode=0x76, step=3, active_pins=[]) 

# =============================================================================
# ARITHMETIC & LOGIC (REGISTER)
# =============================================================================

# --- ADC C: Add Register C to Accumulator WITH CARRY (89H) ---
# Adds C + A + CY. Used for 16-bit math.
microcode(opcode=0x89, step=3, active_pins=['ec', 'ltmp', 'lact'])
microcode(opcode=0x89, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='ADC')

# --- SBB D: Subtract Register D from Accumulator WITH BORROW (9AH) ---
# Subtracts A - D - CY. 
microcode(opcode=0x9A, step=3, active_pins=['ed', 'ltmp', 'lact'])
microcode(opcode=0x9A, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='SBB')

# --- ANA E: Logical AND Register E with Accumulator (A3H) ---
# Performs a bitwise AND between E and A.
microcode(opcode=0xA3, step=3, active_pins=['ee', 'ltmp', 'lact'])
microcode(opcode=0xA3, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='ANA')

# --- ORA H: Logical OR Register H with Accumulator (B4H) ---
# Performs a bitwise OR between H and A.
microcode(opcode=0xB4, step=3, active_pins=['eh', 'ltmp', 'lact'])
microcode(opcode=0xB4, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='ORA')

# --- XRA L: Logical XOR Register L with Accumulator (ADH) ---
# Performs a bitwise Exclusive-OR. (XRA A is commonly used to clear the Accumulator!)
microcode(opcode=0xAD, step=3, active_pins=['el', 'ltmp', 'lact'])
microcode(opcode=0xAD, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='XRA')

# =============================================================================
# ARITHMETIC & LOGIC (IMMEDIATE)
# =============================================================================

# --- ADI byte: Add Immediate Data to Accumulator (C6H) ---
microcode(opcode=0xC6, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xC6, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xC6, step=5, active_pins=['emdr', 'ltmp', 'lact'])# T6: MDR to ALU buffers
microcode(opcode=0xC6, step=6, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='ADD') # T7: Calculate!

# --- CPI byte: Compare Immediate Data with Accumulator (FEH) ---
# Sets the Zero flag if A == byte, but DOES NOT change A.
microcode(opcode=0xFE, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xFE, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xFE, step=5, active_pins=['emdr', 'ltmp', 'lact'])# T6: MDR to ALU buffers
microcode(opcode=0xFE, step=6, active_pins=['lflgs', 'u_reset'], alu_op='CMP') # T7: Compare flags ONLY (Notice 'la' is missing!)

# --- ANI byte: Logical AND Immediate Data with Accumulator (E6H) ---
microcode(opcode=0xE6, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xE6, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xE6, step=5, active_pins=['emdr', 'ltmp', 'lact'])# T6: MDR to ALU buffers
microcode(opcode=0xE6, step=6, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='ANA') # T7: Calculate!

# =============================================================================
# EXTENDED POINTERS & INDIRECT ADDRESSING
# =============================================================================

# --- LXI H, d16: Load 16-bit Immediate Data into HL (21H) ---
# This instruction reads the next TWO bytes from your program and loads them
# into L and H. It takes 3 bytes of RAM total and pushes our 3-bit step counter
# to its absolute limit (Step 7)!
microcode(opcode=0x21, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0x21, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR (Read Low Byte), PC++
microcode(opcode=0x21, step=5, active_pins=['emdr', 'll', 'ep', 'lmar']) # T6: MDR to L. Simultaneously, PC to MAR!
microcode(opcode=0x21, step=6, active_pins=['rmdr', 'cp'])          # T7: RAM to MDR (Read High Byte), PC++
microcode(opcode=0x21, step=7, active_pins=['emdr', 'lh', 'u_reset']) # T8: MDR to H. Done!

# --- MOV A, M: Move Data at Address [HL] into Accumulator (7EH) ---
# The HL pointer is sent to the MAR, and the data at that address is read into A.
microcode(opcode=0x7E, step=3, active_pins=['ehl', 'lmar'])         # T4: HL to Address Bus, Load MAR
microcode(opcode=0x7E, step=4, active_pins=['rmdr'])                # T5: Read RAM into MDR
microcode(opcode=0x7E, step=5, active_pins=['emdr', 'la', 'u_reset']) # T6: MDR to Data Bus, Load Accumulator. Done.

# --- MOV M, A: Store Accumulator into Address [HL] (77H) ---
# The HL pointer is sent to the MAR, and the Accumulator is written into RAM.
microcode(opcode=0x77, step=3, active_pins=['ehl', 'lmar'])         # T4: HL to Address Bus, Load MAR
microcode(opcode=0x77, step=4, active_pins=['ea', 'lmdr'])          # T5: Accumulator to Data Bus, Load MDR
microcode(opcode=0x77, step=5, active_pins=['we', 'u_reset'])       # T6: Write Enable (MDR saves into RAM). Done.

# =============================================================================
# THE STACK (RECURSION & SUBROUTINES)
# =============================================================================

# --- PUSH B: Save Register Pair BC to the Stack (C5H) ---
# Properly pipelined to avoid timing race conditions.
microcode(opcode=0xC5, step=3, active_pins=['ds'])                   # T4: Decrement SP
microcode(opcode=0xC5, step=4, active_pins=['es', 'lmar'])           # T5: Push new SP to MAR
microcode(opcode=0xC5, step=5, active_pins=['eb', 'lmdr'])           # T6: Load High Byte (B) into MDR
microcode(opcode=0xC5, step=6, active_pins=['we'])                   # T7: Write MDR to RAM
microcode(opcode=0xC5, step=7, active_pins=['ds'])                   # T8: Decrement SP
microcode(opcode=0xC5, step=8, active_pins=['es', 'lmar'])           # T9: Push new SP to MAR
microcode(opcode=0xC5, step=9, active_pins=['ec', 'lmdr'])           # T10: Load Low Byte (C) into MDR
microcode(opcode=0xC5, step=10, active_pins=['we', 'u_reset'])       # T11: Write MDR to RAM. Done.

# --- POP B: Restore Register Pair BC from the Stack (C1H) ---
# The Stack shrinks UP. We read Low Byte (C), increment SP, read High Byte (B), increment SP.
microcode(opcode=0xC1, step=3, active_pins=['es', 'lmar'])          # T4: SP to MAR
microcode(opcode=0xC1, step=4, active_pins=['rmdr', 'cs'])          # T5: Read RAM to MDR, SP++
microcode(opcode=0xC1, step=5, active_pins=['emdr', 'lc'])          # T6: MDR to C register
microcode(opcode=0xC1, step=6, active_pins=['es', 'lmar'])          # T7: SP to MAR
microcode(opcode=0xC1, step=7, active_pins=['rmdr', 'cs'])          # T8: Read RAM to MDR, SP++
microcode(opcode=0xC1, step=8, active_pins=['emdr', 'lb', 'u_reset']) # T9: MDR to B register. Done.

# --- RET: Return from Subroutine (C9H) ---
# The CPU pops the top two bytes off the stack directly into the Program Counter.
microcode(opcode=0xC9, step=3, active_pins=['es', 'lmar'])          # T4: SP to MAR
microcode(opcode=0xC9, step=4, active_pins=['rmdr', 'cs'])          # T5: Read RAM (Low Address), SP++
microcode(opcode=0xC9, step=5, active_pins=['emdr', 'lp_lo'])       # T6: MDR directly into PC Low
microcode(opcode=0xC9, step=6, active_pins=['es', 'lmar'])          # T7: SP to MAR
microcode(opcode=0xC9, step=7, active_pins=['rmdr', 'cs'])          # T8: Read RAM (High Address), SP++
microcode(opcode=0xC9, step=8, active_pins=['emdr', 'lp_hi', 'u_reset']) # T9: MDR directly into PC High. Done!

# --- MVI A, byte (3EH) ---
microcode(opcode=0x3E, step=3, active_pins=['ep', 'lmar'])          
microcode(opcode=0x3E, step=4, active_pins=['rmdr', 'cp'])          
microcode(opcode=0x3E, step=5, active_pins=['emdr', 'la', 'u_reset']) 

# --- OUT (D3H) ---
microcode(opcode=0xD3, step=3, active_pins=['ea', 'lout', 'u_reset'])

# --- LXI SP, d16 (31H) ---
microcode(opcode=0x31, step=3, active_pins=['ep', 'lmar'])
microcode(opcode=0x31, step=4, active_pins=['rmdr', 'cp'])
microcode(opcode=0x31, step=5, active_pins=['emdr', 'ls_lo', 'ep', 'lmar'])
microcode(opcode=0x31, step=6, active_pins=['rmdr', 'cp'])
microcode(opcode=0x31, step=7, active_pins=['emdr', 'ls_hi', 'u_reset'])

# --- LXI B, d16 (01H) ---
microcode(opcode=0x01, step=3, active_pins=['ep', 'lmar'])
microcode(opcode=0x01, step=4, active_pins=['rmdr', 'cp'])
microcode(opcode=0x01, step=5, active_pins=['emdr', 'lc', 'ep', 'lmar'])
microcode(opcode=0x01, step=6, active_pins=['rmdr', 'cp'])
microcode(opcode=0x01, step=7, active_pins=['emdr', 'lb', 'u_reset'])

# 2. ADD THE CALL INSTRUCTION (CDH)
# Notice how this perfectly maximizes the 16-state limit!
microcode(opcode=0xCD, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xCD, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xCD, step=5, active_pins=['emdr', 'lz'])          # T6: Load Target Low Byte into Z
microcode(opcode=0xCD, step=6, active_pins=['ep', 'lmar'])          # T7: PC to MAR
microcode(opcode=0xCD, step=7, active_pins=['rmdr', 'cp'])          # T8: RAM to MDR, PC++
microcode(opcode=0xCD, step=8, active_pins=['emdr', 'lw'])          # T9: Load Target High Byte into W. (PC is now pointing at Return Address!)
microcode(opcode=0xCD, step=9, active_pins=['ds', 'es', 'lmar'])    # T10: SP--, SP to MAR
microcode(opcode=0xCD, step=10, active_pins=['ep_data_hi', 'lmdr', 'we']) # T11: Write PC High to RAM
microcode(opcode=0xCD, step=11, active_pins=['ds', 'es', 'lmar'])   # T12: SP--, SP to MAR
microcode(opcode=0xCD, step=12, active_pins=['ep_data_lo', 'lmdr', 'we']) # T13: Write PC Low to RAM
microcode(opcode=0xCD, step=13, active_pins=['ew', 'lp_hi'])        # T14: W into PC High
microcode(opcode=0xCD, step=14, active_pins=['ez', 'lp_lo', 'u_reset']) # T15: Z into PC Low. JUMP!

# =============================================================================
# CONTROL FLOW & BRANCHING
# =============================================================================

# --- JMP: Unconditional Jump (C3H) ---
# Fetches the next two bytes into Z and W, then dumps them into the PC.
microcode(opcode=0xC3, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xC3, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xC3, step=5, active_pins=['emdr', 'lz'])          # T6: MDR into Z (Low Target)
microcode(opcode=0xC3, step=6, active_pins=['ep', 'lmar'])          # T7: PC to MAR
microcode(opcode=0xC3, step=7, active_pins=['rmdr', 'cp'])          # T8: RAM to MDR, PC++
microcode(opcode=0xC3, step=8, active_pins=['emdr', 'lw'])          # T9: MDR into W (High Target)
microcode(opcode=0xC3, step=9, active_pins=['ew', 'lp_hi'])         # T10: W into PC High
microcode(opcode=0xC3, step=10, active_pins=['ez', 'lp_lo', 'u_reset']) # T11: Z into PC Low. JUMP!

# --- JNZ: Jump if Not Zero (C2H) ---
microcode(opcode=0xC2, step=3, active_pins=['ep', 'lmar'])          # T4: PC to MAR
microcode(opcode=0xC2, step=4, active_pins=['rmdr', 'cp'])          # T5: RAM to MDR, PC++
microcode(opcode=0xC2, step=5, active_pins=['emdr', 'lz'])          # T6: MDR into Z (Low Target)
microcode(opcode=0xC2, step=6, active_pins=['ep', 'lmar'])          # T7: PC to MAR
microcode(opcode=0xC2, step=7, active_pins=['rmdr', 'cp'])          # T8: RAM to MDR, PC++
microcode(opcode=0xC2, step=8, active_pins=['emdr', 'lw'])          # T9: MDR into W (High Target)
microcode(opcode=0xC2, step=9, active_pins=['check_cond'])          # T10: ABORT IF FAILED! (PC is now safely past the data)
microcode(opcode=0xC2, step=10, active_pins=['ew', 'lp_hi'])        # T11: W into PC High
microcode(opcode=0xC2, step=11, active_pins=['ez', 'lp_lo', 'u_reset']) # T12: Z into PC Low. JUMP!

# --- DCR A: Decrement Accumulator (3DH) ---
# We need a way to count down our loop! This subtracts 1 from A and updates flags.
microcode(opcode=0x3D, step=3, active_pins=['ea', 'ltmp', 'lact'])
microcode(opcode=0x3D, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='DCR')

# =============================================================================
# THE GREEN ZONE: EXTENDED LOADS & MULTI-POINTER STACK
# =============================================================================

# --- LXI D, d16: Load 16-bit Immediate Data into DE (11H) ---
microcode(opcode=0x11, step=3, active_pins=['ep', 'lmar'])
microcode(opcode=0x11, step=4, active_pins=['rmdr', 'cp'])
microcode(opcode=0x11, step=5, active_pins=['emdr', 'le', 'ep', 'lmar']) 
microcode(opcode=0x11, step=6, active_pins=['rmdr', 'cp'])
microcode(opcode=0x11, step=7, active_pins=['emdr', 'ld', 'u_reset']) 

# --- PUSH D: Save Register Pair DE to the Stack (D5H) ---
microcode(opcode=0xD5, step=3, active_pins=['ds'])
microcode(opcode=0xD5, step=4, active_pins=['es', 'lmar'])
microcode(opcode=0xD5, step=5, active_pins=['ed', 'lmdr'])
microcode(opcode=0xD5, step=6, active_pins=['we'])
microcode(opcode=0xD5, step=7, active_pins=['ds'])
microcode(opcode=0xD5, step=8, active_pins=['es', 'lmar'])
microcode(opcode=0xD5, step=9, active_pins=['ee', 'lmdr'])
microcode(opcode=0xD5, step=10, active_pins=['we', 'u_reset'])

# --- POP D: Restore Register Pair DE from the Stack (D1H) ---
microcode(opcode=0xD1, step=3, active_pins=['es', 'lmar'])
microcode(opcode=0xD1, step=4, active_pins=['rmdr', 'cs'])
microcode(opcode=0xD1, step=5, active_pins=['emdr', 'le'])
microcode(opcode=0xD1, step=6, active_pins=['es', 'lmar'])
microcode(opcode=0xD1, step=7, active_pins=['rmdr', 'cs'])
microcode(opcode=0xD1, step=8, active_pins=['emdr', 'ld', 'u_reset'])

# --- PUSH H: Save Register Pair HL to the Stack (E5H) ---
microcode(opcode=0xE5, step=3, active_pins=['ds'])
microcode(opcode=0xE5, step=4, active_pins=['es', 'lmar'])
microcode(opcode=0xE5, step=5, active_pins=['eh', 'lmdr'])
microcode(opcode=0xE5, step=6, active_pins=['we'])
microcode(opcode=0xE5, step=7, active_pins=['ds'])
microcode(opcode=0xE5, step=8, active_pins=['es', 'lmar'])
microcode(opcode=0xE5, step=9, active_pins=['el', 'lmdr'])
microcode(opcode=0xE5, step=10, active_pins=['we', 'u_reset'])

# --- POP H: Restore Register Pair HL from the Stack (E1H) ---
microcode(opcode=0xE1, step=3, active_pins=['es', 'lmar'])
microcode(opcode=0xE1, step=4, active_pins=['rmdr', 'cs'])
microcode(opcode=0xE1, step=5, active_pins=['emdr', 'll'])
microcode(opcode=0xE1, step=6, active_pins=['es', 'lmar'])
microcode(opcode=0xE1, step=7, active_pins=['rmdr', 'cs'])
microcode(opcode=0xE1, step=8, active_pins=['emdr', 'lh', 'u_reset'])

# --- XRI d8: Logical XOR Immediate Data with Accumulator (EEH) ---
microcode(opcode=0xEE, step=3, active_pins=['ep', 'lmar'])
microcode(opcode=0xEE, step=4, active_pins=['rmdr', 'cp'])
microcode(opcode=0xEE, step=5, active_pins=['emdr', 'ltmp', 'lact'])
microcode(opcode=0xEE, step=6, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='XRA')

# =============================================================================
# THE BLUE ZONE: INTERNAL REGISTER ROUTING (DATA SWAPPERS)
# =============================================================================
# These move data seamlessly between registers in a single clock cycle
# without ever touching the ALU.

# --- MOV A, C (79H) ---
microcode(opcode=0x79, step=3, active_pins=['ec', 'la', 'u_reset'])

# --- MOV C, A (4FH) ---
microcode(opcode=0x4F, step=3, active_pins=['ea', 'lc', 'u_reset'])

# --- MOV A, E (7BH) ---
microcode(opcode=0x7B, step=3, active_pins=['ee', 'la', 'u_reset'])

# --- MOV E, A (5FH) ---
microcode(opcode=0x5F, step=3, active_pins=['ea', 'le', 'u_reset'])

# --- MOV A, L (7DH) ---
microcode(opcode=0x7D, step=3, active_pins=['el', 'la', 'u_reset'])

# --- MOV L, A (6FH) ---
microcode(opcode=0x6F, step=3, active_pins=['ea', 'll', 'u_reset'])

# --- INR A (3CH) ---
# We need this to actually do the math once the data is in the Accumulator!
microcode(opcode=0x3C, step=3, active_pins=['ea', 'ltmp', 'lact'])
microcode(opcode=0x3C, step=4, active_pins=['la', 'alu_to_a', 'lflgs', 'u_reset'], alu_op='INR')

# =============================================================================
# THE DECISION MAKERS (MAGNITUDE JUMPS)
# =============================================================================
# When CMP runs, it sets the Carry Flag if the Accumulator is LESS THAN the target.
# Because you wired the condition multiplexer in cu.v to check opcode bits [5:3], 
# the 'check_cond' pin magically handles the boolean logic for us!

# --- JC: Jump if Carry (DAH) ---
microcode(opcode=0xDA, step=3, active_pins=['ep', 'lmar'])          
microcode(opcode=0xDA, step=4, active_pins=['rmdr', 'cp'])          
microcode(opcode=0xDA, step=5, active_pins=['emdr', 'lz'])          
microcode(opcode=0xDA, step=6, active_pins=['ep', 'lmar'])          
microcode(opcode=0xDA, step=7, active_pins=['rmdr', 'cp'])          
microcode(opcode=0xDA, step=8, active_pins=['emdr', 'lw'])          
microcode(opcode=0xDA, step=9, active_pins=['check_cond'])          # ABORT IF FAILED!
microcode(opcode=0xDA, step=10, active_pins=['ew', 'lp_hi'])        
microcode(opcode=0xDA, step=11, active_pins=['ez', 'lp_lo', 'u_reset'])

# --- JNC: Jump if No Carry (D2H) ---
microcode(opcode=0xD2, step=3, active_pins=['ep', 'lmar'])          
microcode(opcode=0xD2, step=4, active_pins=['rmdr', 'cp'])          
microcode(opcode=0xD2, step=5, active_pins=['emdr', 'lz'])          
microcode(opcode=0xD2, step=6, active_pins=['ep', 'lmar'])          
microcode(opcode=0xD2, step=7, active_pins=['rmdr', 'cp'])          
microcode(opcode=0xD2, step=8, active_pins=['emdr', 'lw'])          
microcode(opcode=0xD2, step=9, active_pins=['check_cond'])          # ABORT IF FAILED!
microcode(opcode=0xD2, step=10, active_pins=['ew', 'lp_hi'])        
microcode(opcode=0xD2, step=11, active_pins=['ez', 'lp_lo', 'u_reset'])

# =============================================================================
# MULTI-POINTER ARRAY OPERATIONS
# =============================================================================

# --- LDAX B: Load Accumulator from Address [BC] (0AH) ---
# Uses the BC register pair as a Left Array Pointer
microcode(opcode=0x0A, step=3, active_pins=['ebc', 'lmar'])         # T4: BC to MAR
microcode(opcode=0x0A, step=4, active_pins=['rmdr'])                # T5: Read RAM
microcode(opcode=0x0A, step=5, active_pins=['emdr', 'la', 'u_reset']) # T6: MDR to Accumulator

# --- STAX D: Store Accumulator to Address [DE] (12H) ---
# Uses the DE register pair as a Right Array Pointer
microcode(opcode=0x12, step=3, active_pins=['ede', 'lmar'])         # T4: DE to MAR
microcode(opcode=0x12, step=4, active_pins=['ea', 'lmdr'])          # T5: Accumulator to MDR
microcode(opcode=0x12, step=5, active_pins=['we', 'u_reset'])       # T6: Write MDR to RAM

# --- CMP M: Compare Accumulator with Memory [HL] (BEH) ---
# Subtracts the data at address [HL] from A to set flags, but doesn't change A!
microcode(opcode=0xBE, step=3, active_pins=['ehl', 'lmar'])         # T4: HL to MAR
microcode(opcode=0xBE, step=4, active_pins=['rmdr'])                # T5: Read RAM
microcode(opcode=0xBE, step=5, active_pins=['emdr', 'ltmp', 'lact'])# T6: MDR to ALU Buffers
microcode(opcode=0xBE, step=6, active_pins=['lflgs', 'u_reset'], alu_op='CMP') # T7: Compare & Set Flags

# =============================================================================
# 4. GENERATE THE .MEM FILE
# =============================================================================
def generate_file():
    filename = "microcode.mem"
    with open(filename, 'w') as f:
        f.write("// SAP-3 44-Bit Microcode ROM\n")
        f.write("// Format: 11 hex characters per line (44 bits)\n\n")
        
        for word in rom:
            hex_string = f"{word:013X}"
            f.write(f"{hex_string}\n")
            
    print(f"Success: {filename} generated. Motherboard is ready to boot.")

if __name__ == "__main__":
    generate_file()