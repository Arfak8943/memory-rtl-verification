`timescale 1ns/1ps
module tb;
  parameter FAULT=0;
  logic clk=0, we=0, re=0;
  logic [7:0] addr=0, din=0, dout;
  logic parity_error;
  logic [7:0] expected [0:255];
  integer checks=0, failures=0, seed=42, i, a, d, junk;
  ram #(.FAULT(FAULT)) dut(.*);
  always #5 clk=~clk;
  task automatic write_word(input logic [7:0] ad, val);
    @(negedge clk); addr=ad; din=val; we=1; re=0;
    @(posedge clk); #1; expected[ad]=val;
  endtask
  task automatic read_check(input logic [7:0] ad);
    @(negedge clk); addr=ad; we=0; re=1;
    @(posedge clk); #1; checks=checks+1;
    assert (dout === expected[ad] && parity_error === 1'b0) else begin
      failures=failures+1;
      $display("FAIL addr=%0d expected=%02h actual=%02h parity=%b",ad,expected[ad],dout,parity_error);
    end
  endtask
  initial begin
    if ($value$plusargs("SEED=%d",seed)) begin end
    junk=$urandom(seed);
    $dumpfile("memory.vcd"); $dumpvars(0,tb);
    // Initialize every location before reading; complementary halves catch address aliasing.
    for(i=0;i<256;i=i+1) write_word(i,i);
    for(i=0;i<256;i=i+1) read_check(i);
    for(i=0;i<128;i=i+1) begin
      a=$urandom_range(255,0); d=$urandom_range(255,0);
      write_word(a,d); read_check(a);
    end
    // Verify untouched locations and persistence after random overwrites.
    for(i=0;i<256;i=i+1) read_check(i);
    $display("SUMMARY checks=%0d failures=%0d",checks,failures);
    if(failures>0) $fatal(1,"Verification failed");
    $finish;
  end
endmodule
