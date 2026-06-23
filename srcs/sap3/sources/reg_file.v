`timescale 1ns / 1ps

module reg_file (
    input wire clk,
    input wire clr,
    input wire lb, lc, ld, le, lh, ll, lw, lz,
    input wire eb, ec, ed, ee, eh, el, ew, ez,
    input wire ebc, ede, ehl,
    input wire [7:0] data_bus_in,
    output wire [7:0] data_bus_out,
    output wire [15:0] addr_bus_out
    );
    
    reg [7:0] b_reg, c_reg, d_reg, e_reg, h_reg, l_reg, w_reg, z_reg;
    
    always @(posedge clk, posedge clr) begin
        if (clr) begin
            b_reg <= 8'h00;
            c_reg <= 8'h00;
            d_reg <= 8'h00;
            e_reg <= 8'h00;
            h_reg <= 8'h00;
            l_reg <= 8'h00;
            w_reg <= 8'h00;
            z_reg <= 8'h00;
        end else begin
            if (lb) b_reg <= data_bus_in;
            if (lc) c_reg <= data_bus_in;
            if (ld) d_reg <= data_bus_in;
            if (le) e_reg <= data_bus_in;
            if (lh) h_reg <= data_bus_in;
            if (ll) l_reg <= data_bus_in;
            if (lw) w_reg <= data_bus_in;
            if (lz) z_reg <= data_bus_in;
        end
    end
    
    assign data_bus_out = (eb) ? b_reg :
                          (ec) ? c_reg :
                          (ed) ? d_reg :
                          (ee) ? e_reg :
                          (eh) ? h_reg :
                          (el) ? l_reg : 
                          (ew) ? w_reg : 
                          (ez) ? z_reg : 
                          8'hZZ;
    
    assign addr_bus_out = (ebc) ? {b_reg, c_reg} :
                          (ede) ? {d_reg, e_reg} :
                          (ehl) ? {h_reg, l_reg} :
                          16'hZZZZ;
    
endmodule
