`timescale 1ns / 1ps

module exec_unit (
    input wire clk,
    input wire clr,
    input wire la, lact, ltmp, lflgs,
    input wire alu_to_a,
    input wire ea,
    input wire [4:0] alu_op,
    input wire [7:0] data_bus_in,
    output wire [7:0] data_bus_out,
    output wire [7:0] flags_out
    );
    
    reg [7:0] acc;
    reg [7:0] act;
    reg [7:0] tmp;
    reg [7:0] alu_result;
    reg [7:0] flgs;
    reg carry;
    
    localparam ADD = 5'b00000;
    localparam ADC = 5'b00001;
    localparam SUB = 5'b00010;
    localparam SBB = 5'b00011;
    localparam ANA = 5'b00100;
    localparam XRA = 5'b00101;
    localparam ORA = 5'b00110;
    localparam CMP = 5'b00111;
    localparam RLC = 5'b01000;
    localparam RRC = 5'b01001;
    localparam RAL = 5'b01010;
    localparam RAR = 5'b01011;
    localparam DAA = 5'b01100;  // Unsupported
    localparam CMA = 5'b01101;
    localparam STC = 5'b01110;
    localparam CMC = 5'b01111;
    localparam INR = 5'b10000;
    localparam DCR = 5'b10001;

    localparam FLG_Z = 8'h00;
    localparam FLG_C = 8'h01;
    localparam FLG_P = 8'h02;
    localparam FLG_S = 8'h03;

    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            acc <= 8'h00;
            act <= 8'h00;
            tmp <= 8'h00;
            flgs <= 8'h00;
            carry <= 1'b0;
        end else begin
            if (lact) act <= acc;
            if (ltmp) tmp <= data_bus_in;
            if (la) begin
                if (alu_to_a) acc <= alu_result;
                else acc <= data_bus_in;
            end
            if (lflgs) begin
                flgs[FLG_C] <= (carry == 1'b1); 
                flgs[FLG_Z] <= (alu_result[7:0] == 8'h00);
                flgs[FLG_S] <= alu_result[7];
                flgs[FLG_P] <= ~^alu_result[7:0];
            end
        end
    end
    
    always @(*) begin
        alu_result = 8'h00;
        carry = 1'b0;
    
        case (alu_op)
            ADD: {carry, alu_result} = act + tmp;
            ADC: {carry, alu_result} = act + tmp + flgs[FLG_C];
            SUB: {carry, alu_result} = act - tmp;
            SBB: {carry, alu_result} = act - tmp - flgs[FLG_C];
            ANA: {carry ,alu_result} = {1'b0, act & tmp};
            XRA: {carry, alu_result} = {1'b0, act ^ tmp};
            ORA: {carry, alu_result} = {1'b0, act | tmp};
            CMP: {carry, alu_result} = act - tmp;
            RLC: begin
                carry = act[7];
                alu_result = {act[6:0], act[7]};
            end
            RRC: begin
                carry = act[0];
                alu_result = {act[0], act[7:1]};
            end
            RAL: begin
                carry = act[7];
                alu_result = {act[6:0], flgs[FLG_C]};
            end
            RAR: begin
                carry = act[0];
                alu_result = {flgs[FLG_C], act[7:1]};
            end
            CMA: alu_result = ~act;
            STC: carry = 1'b1;
            CMC: carry = ~flgs[FLG_C];
            INR: alu_result = tmp + 8'h01;
            DCR: alu_result = tmp - 8'h01;
           
            default: begin
                alu_result = 8'h00;
                carry = 1'b0;
            end
        endcase
    end
    
    assign data_bus_out = (ea) ? acc : 8'hZZ;
    assign flags_out = flgs;
    
endmodule
