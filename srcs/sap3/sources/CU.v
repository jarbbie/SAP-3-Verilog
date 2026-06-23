`timescale 1ns / 1ps

/* ============================================================================
   SAP-3 MICROCODE CONTROL WORD MAP (44-Bit)
   ============================================================================
   --- SEQUENCER & INTERNAL CONTROL ---
   [43]    check_cond : 1 = Abort instruction if condition flags fail (for JZ, etc.)
   [42]    u_reset    : 1 = End of instruction (Resets step to 0, returns to Fetch)

   --- EXECUTION UNIT (ALU) ---
   [41:37] alu_op[4:0]: 5-bit math operation code (00000=ADD, 00010=SUB, etc.)
   [36]    alu_to_a   : 1 = Route ALU result to Acc, 0 = Route Data Bus to Acc
   [35]    ea         : Enable Accumulator onto the Data Bus
   [34]    la         : Load Accumulator
   [33]    lact       : Load ACT buffer (Left operand for ALU)
   [32]    ltmp       : Load TMP buffer (Right operand for ALU)
   [31]    lflgs      : Load Flags (S, Z, P, C) from ALU result
   
   --- OUTPUT PORT ---
   [30]    lout       : Load Output Port from Data Bus
   
   --- REGISTER FILE ---
   [29:27] ebc, ede, ehl          : Enable 16-bit register pair onto Address Bus
   [26:21] eb, ec, ed, ee, eh, el : Enable 8-bit register onto Data Bus
   [20:15] lb, lc, ld, le, lh, ll : Load 8-bit register from Data Bus
   
   --- INSTRUCTION REGISTER ---
   [14]    li         : Load Instruction Register from Data Bus
   
   --- MEMORY SUBSYSTEM ---
   [13]    lmar       : Load MAR from Address Bus
   [12]    lmdr       : Load MDR from Data Bus (for writes)
   [11]    rmdr       : Read RAM into MDR
   [10]    we         : Write Enable (Save MDR into RAM)
   [9]     emdr       : Enable MDR onto Data Bus
   
   --- STACK POINTER ---
   [8]     cs         : Count SP Up (Increment for POP)
   [7]     ds         : Count SP Down (Decrement for PUSH)
   [6]     es         : Enable SP onto Address Bus
   [5]     ls_hi      : Load SP High byte from Data Bus
   [4]     ls_lo      : Load SP Low byte from Data Bus
   
   --- PROGRAM COUNTER ---
   [3]     cp         : Count PC Up (Increment)
   [2]     ep         : Enable PC onto Address Bus
   [1]     lp_hi      : Load PC High byte from Data Bus
   [0]     lp_lo      : Load PC Low byte from Data Bus
   ============================================================================ */

module cu (
    input wire clk,
    input wire clr,
    input wire [7:0] flags_in,
    input wire [7:0] opcode_in,
    output wire [47:0] out
    );
    
    // Microcoded ROM: 44-bit width, 11-bit addr (8-bit opcode, 3-bit step ccounter) 
    reg [49:0] u_rom [0:4095];
    wire [11:0] u_addr;
    integer i;
    
    initial begin
        for (i = 0; i <= 4095; i = i + 1) begin
            u_rom[i] = 50'b0;
        end
        
        $readmemh("microcode.mem", u_rom);
    end
    
    reg [3:0] state;
    reg fetch_cycle;
    
    // Address Multiplexer: force to Address to 00H in fetch cycle and opcode in execute cycle
    // NOP which is 00H will start at {00H, 011} to avoid collision
    assign u_addr = (fetch_cycle) ? {8'h00, state} : {opcode_in, state};
    
    wire [49:0] word = u_rom[u_addr];
    
    assign out = word[47:0];
    wire u_reset = word[48];
    wire check_cond = word[49];
    
    // Condition Flag Multiplexer: using opcode 3rd-5th bits as conditional opcode like 8085
    // This is for conditional instruction like JZ, JNZ
    // Flag index: 0=z, 1=c, 2=p, 3=s
    reg cond_met;
    always @(*) begin
        case (opcode_in[5:3])
            3'b000: cond_met = ~flags_in[0]; // NZ (Not Zero)
            3'b001: cond_met = flags_in[0]; // Z (Zero)
            3'b010: cond_met = ~flags_in[1]; // NC (No Carry)
            3'b011: cond_met = flags_in[1]; // C (Carry)
            3'b100: cond_met = ~flags_in[2]; // PO (Parity Odd)
            3'b101: cond_met = flags_in[2]; // PE (Parity Even)
            3'b110: cond_met = ~flags_in[3]; // P (Positive)
            3'b111: cond_met = flags_in[3]; // M (Minus)
        endcase
    end
    wire abort = check_cond & ~cond_met; // Abort if we have to check condition and it's failed
    
    
    // Sequencer
    wire reset = u_reset | abort;
    always @(posedge clk or posedge clr) begin
        if (clr) begin
            state <= 4'b0000;
            fetch_cycle <= 1'b1;
        end else begin
            if (reset) begin
                state <= 4'b0000;
                fetch_cycle <= 1'b1;
            end else begin
                state <= state + 4'b0001;
                if (state == 3'd2) fetch_cycle <= 1'b0;
            end
        end
    end
    
endmodule
