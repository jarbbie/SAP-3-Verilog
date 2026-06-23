`timescale 1ns / 1ps

module ir(
    input wire clk,
    input wire clr,
    input wire li,
    input wire [7:0] data_bus_in,
    output reg [7:0] opcode_out
    );
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            opcode_out <= 8'h00;
        end else if (li) begin
            opcode_out <= data_bus_in;
        end
    end
    
endmodule
