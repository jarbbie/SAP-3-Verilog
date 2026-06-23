`timescale 1ns / 1ps

module memory (
    input wire clk,
    input wire clr,
    input wire lmar, lmdr,
    input wire we, rmdr,
    input wire emdr,
    input wire [15:0] addr_bus_in,
    input wire [7:0] data_bus_in,
    output wire [7:0] data_bus_out
    );
    
    reg [15:0] mem_addr;
    reg [7:0] mdr_reg;
    reg [7:0] ram[0:65535];
    integer i;
    
    initial begin
        for (i = 0; i < 65536; i = i + 1) begin
            ram[i] = 8'h00;
        end
        
        $readmemh("program.mem", ram);
    end
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            mem_addr <= 16'h0000;
            mdr_reg <= 8'h00;
        end else begin
            if (lmar) mem_addr <= addr_bus_in;
            if (lmdr) mdr_reg <= data_bus_in;
            if (rmdr) mdr_reg <= ram[mem_addr];
            if (we) ram[mem_addr] <= mdr_reg;
        end
    end
    
    assign data_bus_out = (emdr) ? mdr_reg : 8'hZZ;
    
endmodule
