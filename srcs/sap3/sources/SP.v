`timescale 1ns / 1ps

module sp (
    input wire clk,
    input wire clr,
    input wire cs,
    input wire ds,
    input wire ls_hi,
    input wire ls_lo,
    input wire es,
    input wire [7:0] data_bus_in,
    output wire [15:0] addr_bus_out
    );
    
    reg [15:0] sp_reg;
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            sp_reg <= 16'h0000;
        end else if (ls_hi) begin
            sp_reg[15:8] <= data_bus_in[7:0];
        end else if (ls_lo) begin
            sp_reg[7:0] <= data_bus_in[7:0];
        end else if (cs) begin
            sp_reg <= sp_reg + 16'h0001;
        end else if (ds) begin
            sp_reg <= sp_reg - 16'h0001;
        end
    end
    
    assign addr_bus_out = (es) ? sp_reg : 16'hZZZZ;
    
endmodule
