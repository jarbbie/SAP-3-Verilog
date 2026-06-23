`timescale 1ns / 1ps

module output_port (
    input wire clk,
    input wire clr,
    input wire lout,
    input wire [7:0] data_bus_in,
    output reg [7:0] port_out
    );
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            port_out <= 8'h00;
        end else if (lout) begin
            port_out <= data_bus_in;
        end
    end
    
endmodule
