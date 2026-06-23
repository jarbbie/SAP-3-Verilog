`timescale 1ns / 1ps

module pc (
    input wire clk,
    input wire clr,
    input wire cp,
    input wire lp_hi,
    input wire lp_lo,
    input wire ep,
    input wire ep_data_hi,
    input wire ep_data_lo,
    input wire [7:0] data_bus_in,
    output wire [7:0] data_bus_out,
    output wire [15:0] addr_bus_out
    );
    
    reg [15:0] pc_reg;
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            pc_reg <= 16'h0000;
        end else if (lp_hi) begin
            pc_reg[15:8] <= data_bus_in[7:0];
        end else if (lp_lo) begin
            pc_reg[7:0] <= data_bus_in[7:0];
        end else if (cp) begin
            pc_reg <= pc_reg + 16'h0001;
        end
    end
    
    assign addr_bus_out = (ep) ? pc_reg : 16'hZZZZ;
    
    assign data_bus_out = (ep_data_hi) ? pc_reg[15:8] : 
                          (ep_data_lo) ? pc_reg[7:0] : 8'hZZ;
    
    
endmodule
