`timescale 1ns / 1ps

module cpu (
    input clk,
    input clr,
    output wire [7:0] port_out
    );
    
    wire [15:0] addr_bus;
    wire [7:0] data_bus;
    
    wire [7:0] ir_out;
    wire [7:0] flags_out;
    wire [47:0] ctrl;
    
    cu control_unit (
        .clk(clk),
        .clr(clr),
        .flags_in(flags_out),
        .opcode_in(ir_out),
        .out(ctrl)
    );
    
    wire ew = ctrl[47]; wire ez = ctrl[46];
    wire lw = ctrl[45]; wire lz = ctrl[44];
    wire ep_data_hi = ctrl[43];
    wire ep_data_lo = ctrl[42];
    wire [4:0] alu_op = ctrl[41:37];
    wire alu_to_a = ctrl[36]; wire ea = ctrl[35]; 
    wire la = ctrl[34]; wire lact = ctrl[33]; wire ltmp = ctrl[32]; wire lflgs = ctrl[31];
    wire lout = ctrl[30];
    wire ebc = ctrl[29]; wire ede = ctrl[28]; wire ehl = ctrl[27];
    wire eb = ctrl[26]; wire ec = ctrl[25]; wire ed = ctrl[24]; wire ee = ctrl[23]; wire eh = ctrl[22]; wire el = ctrl[21];
    wire lb = ctrl[20]; wire lc = ctrl[19]; wire ld = ctrl[18]; wire le = ctrl[17]; wire lh = ctrl[16]; wire ll = ctrl[15];
    wire li = ctrl[14];
    wire lmar = ctrl[13]; wire lmdr = ctrl[12]; wire rmdr = ctrl[11]; wire we = ctrl[10]; wire emdr = ctrl[9];
    wire cs = ctrl[8]; wire ds = ctrl[7]; wire es = ctrl[6]; wire ls_hi = ctrl[5]; wire ls_lo = ctrl[4];
    wire cp = ctrl[3]; wire ep = ctrl[2]; wire lp_hi = ctrl[1]; wire lp_lo = ctrl[0];
    
    ir instruction_register (
        .clk(clk),
        .clr(clr),
        .li(li),
        .data_bus_in(data_bus),
        .opcode_out(ir_out)
    );
    
    exec_unit alu (
        .clk(clk), .clr(clr),
        .la(la), .lact(lact), .ltmp(ltmp), .lflgs(lflgs),
        .alu_to_a(alu_to_a), .ea(ea),
        .alu_op(alu_op),
        .data_bus_in(data_bus),
        .data_bus_out(data_bus),
        .flags_out(flags_out)
    );
    
    reg_file registers (
        .clk(clk), .clr(clr),
        .lb(lb), .lc(lc), .ld(ld), .le(le), .lh(lh), .ll(ll), .lw(lw), .lz(lz),
        .eb(eb), .ec(ec), .ed(ed), .ee(ee), .eh(eh), .el(el), .ew(ew), .ez(ez),
        .ebc(ebc), .ede(ede), .ehl(ehl),
        .data_bus_in(data_bus),
        .data_bus_out(data_bus),
        .addr_bus_out(addr_bus)
    );
    
    pc program_counter (
        .clk(clk), .clr(clr),
        .cp(cp), .ep(ep), .lp_hi(lp_hi), .lp_lo(lp_lo),
        .ep_data_hi(ep_data_hi),
        .ep_data_lo(ep_data_lo),
        .data_bus_in(data_bus),
        .data_bus_out(data_bus),
        .addr_bus_out(addr_bus)
    );
    
    sp stack_pointer (
        .clk(clk), .clr(clr),
        .cs(cs), .ds(ds), .es(es), .ls_hi(ls_hi), .ls_lo(ls_lo),
        .data_bus_in(data_bus),
        .addr_bus_out(addr_bus)
    );
    
    memory memory_subsystem (
        .clk(clk),
        .lmar(lmar), .lmdr(lmdr), .rmdr(rmdr), .we(we), .emdr(emdr),
        .addr_bus_in(addr_bus),
        .data_bus_in(data_bus),
        .data_bus_out(data_bus)
    );
    
    output_port output_register (
        .clk(clk), .clr(clr),
        .lout(lout),
        .data_bus_in(data_bus),
        .port_out(port_out)
    );

endmodule
