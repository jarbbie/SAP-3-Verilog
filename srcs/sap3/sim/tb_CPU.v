`timescale 1ns / 1ps

module tb_cpu ();
    
    reg clk;
    reg clr;
    
    wire [7:0] port_out;
    
    cpu uut (
        .clk(clk),
        .clr(clr),
        .port_out(port_out)
    );
    
    always #500 clk = ~clk;
    
    initial begin
        
        clk = 0;
        clr = 1;
        
        #2000;
        
        clr = 0;
        
        $display("");
        
        #100_000_000;
        
        $finish;
    end
    
    always @(posedge clk) begin
        if (uut.ir_out == 8'h76) begin
            $display("[System Halted] Final port data: %H", port_out);
            #1000;
            $finish;
        end
    end
    
endmodule
