`timescale 1ns / 1ps

module con_unit (
    input wire clk,
    input wire clr,
    input wire li,
    input wire [7:0] flags_in,
    input wire [7:0] data_bus_in,
    output wire [41:0] con
    );
    
    reg [7:0] opcode;
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            opcode <= 8'h00;
        end else if (li) begin
            opcode <= data_bus_in;
        end
    end
    
    
    
endmodule
