`timescale 1ns / 1ps

module gpr (
    input wire clk,
    input wire clr,
    input wire load,
    input wire enable,
    input wire [7:0] data_bus,
    output wire [7:0] data_bus,
    output wire [15:0] addr_bus
    );
    
    reg [7:0] data;
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            
        end
    end
    
endmodule
